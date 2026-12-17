"""Targeted vacancy state regressions; isolated schemas, no external services."""
from uuid import uuid4

from fastapi.testclient import TestClient

from test_api import DatabaseTestCase, app, get_conn
from app.connectors import Listing
from app.contracts import Opportunity
from app.sources import ingest, seed_registry
from app.notifications import select_matches

HEADERS = {"X-Requested-With": "CareerCards"}


class VacancyStateTests(DatabaseTestCase):
    def setUp(self):
        super().setUp()
        user = self.client.post("/api/account/register", json={"email": "refinement@example.test", "password": "synthetic-password"}).json()
        self.client.post("/api/me/preferences", headers=HEADERS,
            json={"context_version": user["context_version"], "preferences": {"study_field": "Law", "categories": ["internship"]}}).raise_for_status()
        with get_conn() as conn:
            seed_registry(conn)
            source = conn.execute("select * from sources where id='hr-ge'").fetchone()
            identity = uuid4().hex
            data = Opportunity(category="internship", title="Synthetic law internship", field="Law", student_eligibility="eligible",
                deadline="2027-12-31", deadline_raw="2027-12-31", deadline_precision="day")
            self.vacancy = str(ingest(conn, source, Listing(identity, "https://www.hr.ge/announcement/" + identity,
                "Synthetic law internship", data, structured=True))[0])

    def act(self, action, **extra):
        body = {"event_id": str(uuid4()), "action": action, **extra}
        result = self.client.post(f"/api/opportunities/{self.vacancy}/feedback", headers=HEADERS, json=body)
        self.assertEqual(result.status_code, 200, result.text)
        return result.json(), body

    def ids(self, query="personalized=true", client=None):
        result = (client or self.client).get("/api/opportunities?" + query)
        self.assertEqual(result.status_code, 200, result.text)
        return [item["id"] for item in result.json()["items"]]

    def test_save_unsave_and_explicit_rejection_are_persistent(self):
        self.assertIn(self.vacancy, self.ids())
        saved, body = self.act("save")
        self.assertTrue(saved["state"]["saved"])
        self.assertTrue(saved["state"]["reviewed"])
        self.assertNotIn(self.vacancy, self.ids())
        self.assertIn(self.vacancy, self.ids("saved=true"))
        again = self.client.post(f"/api/opportunities/{self.vacancy}/feedback", headers=HEADERS, json=body).json()
        self.assertTrue(again["duplicate"])
        self.assertEqual(again["state"], saved["state"])
        self.assertEqual(self.client.post("/api/me/searches", headers=HEADERS).json()["total"], 0)
        self.assertEqual(self.client.get("/api/me/recommendations").json()["items"], [])
        updated = self.client.post("/api/me/notifications/preferences", headers=HEADERS,
            json={"inbox": True, "email": False, "paused": False, "threshold": 0, "quiet_start": 0, "quiet_end": 0})
        self.assertEqual(updated.status_code, 200, updated.text)
        self.assertEqual(select_matches(self.client.get("/api/me").json()["id"])["selected"], 0)
        rejected, _ = self.act("dismiss", reason="location", notes="Synthetic private comment")
        self.assertFalse(rejected["state"]["saved"])
        self.assertTrue(rejected["state"]["dismissed"])
        self.assertNotIn(self.vacancy, self.ids("saved=true"))
        self.assertIn(self.vacancy, self.ids("history=true"))
        with TestClient(app) as other:
            other.post("/api/account/login", json={"email": "refinement@example.test", "password": "synthetic-password"}).raise_for_status()
            self.assertNotIn(self.vacancy, self.ids(client=other))
            self.assertNotIn(self.vacancy, self.ids("saved=true", client=other))
        self.act("restore")
        self.assertIn(self.vacancy, self.ids())
        self.act("save")
        unsaved, _ = self.act("unsave")
        self.assertFalse(unsaved["state"]["saved"])
        self.assertFalse(unsaved["state"]["dismissed"])
        self.assertTrue(unsaved["state"]["reviewed"])
        self.assertNotIn(self.vacancy, self.ids())

    def test_positive_review_is_not_a_bookmark_and_is_owner_specific(self):
        result, _ = self.act("helpful")
        self.assertTrue(result["state"]["reviewed"])
        self.assertFalse(result["state"]["saved"])
        self.assertNotIn(self.vacancy, self.ids())
        self.assertNotIn(self.vacancy, self.ids("saved=true"))
        self.assertIn(self.vacancy, self.ids("history=true"))
        feedback = self.client.get("/api/me/feedback").json()["items"]
        self.assertEqual(feedback[0]["action"], "helpful")
        with TestClient(app) as other:
            other.post("/api/account/register", json={"email": "other@example.test", "password": "synthetic-password"}).raise_for_status()
            self.assertIn(self.vacancy, self.ids("", client=other))
        self.act("save")
        rejected, _ = self.act("not_helpful", reason="pay")
        self.assertFalse(rejected["state"]["saved"])
        self.assertTrue(rejected["state"]["dismissed"])
        self.assertNotIn(self.vacancy, self.ids("saved=true"))
