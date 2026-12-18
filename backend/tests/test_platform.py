"""Small platform smoke regressions using the existing disposable DB harness."""
from datetime import datetime, timezone
from uuid import uuid4
from unittest.mock import patch

from fastapi.testclient import TestClient

import test_api as base
from app.accounts import context
from app.connectors import Listing
from app.contracts import FeedbackIn, Opportunity, Preferences, legacy_card
from app.jobs import claim, enqueue, finish
from app.matching import feedback, rank
from app.notifications import select_matches
from app.safe_fetch import FetchError, public_url
from app.sources import ingest, seed_registry


class PlatformSmoke(base.DatabaseTestCase):
    def register(self, client, email):
        response = client.post("/api/account/register", json={"email": email, "password": "synthetic-test-password"})
        self.assertEqual(response.status_code, 200, response.text)
        return response.json()

    def fixture(self, *, category="job", **fields):
        with base.get_conn() as conn:
            seed_registry(conn)
            source = conn.execute("select * from sources where id='hr-ge'").fetchone()
            data = Opportunity(category=category, title="Synthetic opportunity", field="Law", city="ქუთაისი", student_eligibility="eligible",
                               deadline="2027-12-31", deadline_raw="2027-12-31", deadline_precision="day", **fields)
            listing = Listing(str(uuid4()), "https://www.hr.ge/announcement/" + str(uuid4()), "Synthetic public source evidence for smoke testing", data, structured=True)
            first, changed = ingest(conn, source, listing)
            again, changed_again = ingest(conn, source, listing)
            self.assertEqual(first, again)
            self.assertTrue(changed)
            self.assertFalse(changed_again)
            return first

    def test_private_accounts_feedback_context_restart_and_reversal(self):
        first = self.register(self.client, "one@example.test")
        second_client = TestClient(base.app, raise_server_exceptions=False)
        self.addCleanup(second_client.close)
        second = self.register(second_client, "two@example.test")
        opportunity_id = self.fixture()
        event_id = str(uuid4())
        body = {"event_id": event_id, "action": "not_helpful", "reason": "not_my_field"}
        response = self.client.post(f"/api/opportunities/{opportunity_id}/feedback", json=body, headers={"X-Requested-With": "CareerCards"})
        self.assertEqual(response.status_code, 200, response.text)
        self.assertTrue(self.client.post(f"/api/opportunities/{opportunity_id}/feedback", json=body, headers={"X-Requested-With": "CareerCards"}).json()["duplicate"])
        with base.get_conn() as conn:
            one, two = context(conn, first["id"]), context(conn, second["id"])
            data = Opportunity(**conn.execute("select data from opportunities where id=%s", (opportunity_id,)).fetchone()["data"])
            self.assertLess(rank(data, one)["score"], rank(data, two)["score"])
            self.assertEqual(len(one.inferred), 1)
            self.assertEqual(two.inferred, [])
        # A new DB connection/session restoration sees the same context; another
        # account cannot reuse the event ID or select an owner through a body ID.
        self.assertEqual(second_client.post(f"/api/opportunities/{opportunity_id}/feedback", json=body, headers={"X-Requested-With": "CareerCards"}).status_code, 409)
        self.assertEqual(second_client.get("/api/me", params={"user_id": first["id"]}).json()["id"], second["id"])
        self.assertEqual(self.client.post("/api/me/reset-memory", headers={"X-Requested-With": "CareerCards"}).status_code, 200)
        with base.get_conn() as conn:
            self.assertEqual(context(conn, first["id"]).inferred, [])
        self.assertEqual(self.client.post("/api/me/delete", json={"confirm": "DELETE"}, headers={"X-Requested-With": "CareerCards"}).status_code, 200)
        self.assertEqual(self.client.get("/api/me").status_code, 401)
        self.assertEqual(second_client.get("/api/me").status_code, 200)

    def test_worker_lease_recovery_and_notification_dedup_opt_out(self):
        user = self.register(self.client, "worker@example.test")
        opportunity_id = self.fixture()
        with base.get_conn() as conn:
            conn.execute("update users set preferences='{\"study_field\":\"Law\"}',notification_preferences='{\"threshold\":0}',onboarding_complete=true where id=%s", (user["id"],))
            row = enqueue(conn, "notify", "smoke-notify", {"user_id": user["id"]})
        owner = uuid4()
        claimed = claim(owner)
        self.assertEqual(claimed["id"], row["id"])
        self.assertIsNone(claim(uuid4()))
        with base.get_conn() as conn:
            conn.execute("update jobs set lease_until=clock_timestamp()-interval '1 second' where id=%s", (row["id"],))
        next_owner = uuid4()
        recovered = claim(next_owner)
        self.assertEqual(recovered["id"], row["id"])
        self.assertEqual(select_matches(user["id"])["selected"], 1)
        self.assertEqual(select_matches(user["id"])["selected"], 0)
        finish(recovered, next_owner, {"selected": 1})
        with base.get_conn() as conn:
            self.assertEqual(conn.execute("select count(*) as n from notifications").fetchone()["n"], 1)
            self.assertEqual(conn.execute("select count(*) as n from email_outbox").fetchone()["n"], 0)
        stranger = TestClient(base.app)
        self.addCleanup(stranger.close)
        self.register(stranger, "stranger@example.test")
        self.assertEqual(stranger.get("/api/me/notifications").json()["items"], [])
        # Email remains independently usable with inbox disabled; selection alone
        # never sends a message, and verification is still required for queuing.
        self.fixture()
        with base.get_conn() as conn:
            conn.execute("update users set email_verified=true,notification_preferences='{\"threshold\":0,\"inbox\":false,\"email\":true}' where id=%s", (user["id"],))
        self.assertEqual(select_matches(user["id"])["selected"], 1)
        self.assertEqual(self.client.get("/api/me/notifications").json()["items"], [])
        with base.get_conn() as conn:
            self.assertEqual(conn.execute("select count(*) as n from email_outbox where purpose='match'").fetchone()["n"], 1)

    def test_canonical_unknowns_categories_and_public_url_guards(self):
        partial = Opportunity(category="internship", title="Junior role", deadline_raw="15 January", deadline_precision="month_day")
        self.assertEqual(partial.student_eligibility, "unknown")
        with self.assertRaises(ValueError):
            legacy_card(partial)
        course = self.fixture(category="course", fee="100 GEL", topic="Design")
        hackathon = self.fixture(category="hackathon", prize="1000 GEL")
        items = self.client.get("/api/opportunities", params={"group": "learning"}).json()["items"]
        self.assertEqual({item["data"]["category"] for item in items}, {"course", "hackathon"})
        self.assertTrue(all(item["data"]["salary"] is None for item in items))
        for url in ("http://localhost/a", "http://127.0.0.1/", "http://169.254.169.254/", "file:///secret", "https://user:password@example.com"):
            with self.subTest(url=url), self.assertRaises(FetchError):
                public_url(url)
