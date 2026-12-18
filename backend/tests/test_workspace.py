"""Real DB checks for saved-profile search and opt-in notification journeys."""
from unittest.mock import patch

import test_api as base
from app.contracts import NotificationPreferences
from app.contracts import Opportunity, Preferences
from app.accounts import context, digest
from app.db import get_conn
from app.matching import rank
from app.notifications import EmailDeferred, deliver_email, select_matches
import test_platform as platform


class WorkspaceJourneys(base.DatabaseTestCase):
    headers = {"X-Requested-With": "CareerCards"}

    def register(self, suffix="student"):
        r = self.client.post("/api/account/register", json={"email": f"{suffix}@example.test",
                             "password": "synthetic-test-password", "locale": "en"})
        self.assertEqual(r.status_code, 200, r.text)
        return r.json()

    def fixture(self, **fields):
        return platform.PlatformSmoke.fixture(self, **fields)

    def complete_profile(self):
        account = self.client.get("/api/me").json()
        # Delivery fixtures need positive relevance, not only a zero threshold.
        account["preferences"]["study_field"] = "Law"
        r = self.client.post("/api/me/preferences", json={"context_version": account["context_version"],
                             "preferences": account["preferences"]}, headers=self.headers)
        self.assertEqual(r.status_code, 200, r.text)

    def preferences(self, **changes):
        body = NotificationPreferences(quiet_start=0, quiet_end=0, threshold=0, max_per_day=10,
                                       paused=False).model_dump()
        body.update(changes)
        r = self.client.post("/api/me/notifications/preferences", json=body, headers=self.headers)
        self.assertEqual(r.status_code, 200, r.text)
        return body

    def test_manual_search_uses_saved_profile_without_category_override(self):
        self.assertEqual(self.client.get("/api/opportunities?personalized=true").status_code, 401)
        account = self.register()
        self.assertEqual(account["locale"], "en")
        self.assertTrue(account["notification_preferences"]["paused"])
        self.assertEqual(self.client.get("/api/opportunities?personalized=true").status_code, 409)
        job, course = self.fixture(), self.fixture(category="course")
        prefs = account["preferences"] | {"categories": ["course"], "study_field": "Law"}
        saved = self.client.post("/api/me/preferences", json={"context_version": account["context_version"],
                                 "preferences": prefs}, headers=self.headers)
        self.assertEqual(saved.status_code, 200, saved.text)
        result = self.client.get("/api/opportunities?personalized=true").json()
        self.assertTrue(result["personalized"])
        self.assertEqual([x["id"] for x in result["items"]], [str(course)])
        # Even an explicit group cannot silently override a personal category.
        self.assertEqual(self.client.get("/api/opportunities?personalized=true&group=employment").json()["items"], [])
        self.assertEqual(self.client.get("/api/me").json()["preferences"], prefs)
        self.assertNotEqual(str(job), str(course))

    def test_language_change_preserves_profile_version_and_owner(self):
        account = self.register()
        r = self.client.post("/api/me/locale", json={"locale": "ka"}, headers=self.headers)
        self.assertEqual(r.status_code, 200)
        restored = self.client.get("/api/me").json()
        self.assertEqual(restored["locale"], "ka")
        self.assertEqual(restored["context_version"], account["context_version"])
        self.assertEqual(restored["preferences"], account["preferences"])
        self.assertEqual(self.client.post("/api/me/locale", json={"locale": "fr"}, headers=self.headers).status_code, 422)

    def test_unsubscribe_uses_account_locale_and_get_does_not_change_consent(self):
        account = self.register()
        token = "syntheticUnsubscribeToken123"
        with get_conn() as conn:
            conn.execute("update users set unsubscribe_hash=%s,email_verified=true where id=%s", (digest(token), account["id"]))
        self.preferences(email=True)
        page = self.client.get("/api/notifications/unsubscribe", params={"token": token})
        self.assertIn('lang="en"', page.text)
        self.assertIn("Pause email notifications", page.text)
        self.assertTrue(self.client.get("/api/me").json()["notification_preferences"]["email"])
        result = self.client.post("/api/notifications/unsubscribe", content="token="+token+"&locale=en",
                                  headers={"Content-Type": "application/x-www-form-urlencoded"})
        self.assertEqual(result.status_code, 200)
        self.assertIn("Emails paused", result.text)
        self.assertFalse(self.client.get("/api/me").json()["notification_preferences"]["email"])

    def test_inbox_frequency_is_persisted_rescheduled_and_deduplicated(self):
        account = self.register()
        self.fixture()
        self.assertEqual(select_matches(account["id"])["status"], "paused")
        self.preferences(cadence="instant")
        self.assertEqual(select_matches(account["id"])["status"], "profile_incomplete")
        self.complete_profile()
        self.assertEqual(select_matches(account["id"])["selected"], 1)
        self.assertEqual(select_matches(account["id"])["selected"], 0)
        self.assertEqual(len(self.client.get("/api/me/notifications").json()["items"]), 1)
        self.preferences(cadence="daily")
        self.fixture()
        self.assertEqual(select_matches(account["id"])["selected"], 1)
        self.assertEqual(len(self.client.get("/api/me/notifications").json()["items"]), 1)
        self.assertEqual(self.client.get("/api/me").json()["notification_preferences"]["cadence"], "daily")
        self.preferences(cadence="instant")
        self.assertEqual(len(self.client.get("/api/me/notifications").json()["items"]), 2)

    def test_disable_cancels_future_notifications_and_old_jobs_cannot_send_early(self):
        account = self.register()
        self.complete_profile()
        self.fixture()
        with base.get_conn() as conn:
            conn.execute("update users set email_verified=true where id=%s", (account["id"],))
        self.preferences(cadence="daily", email=True)
        self.assertEqual(select_matches(account["id"])["selected"], 1)
        with base.get_conn() as conn:
            outbox = conn.execute("select id from email_outbox where purpose='match'").fetchone()["id"]
        with patch("app.notifications.transport_status", return_value={"configured": True}), patch("app.notifications._send") as sender:
            with self.assertRaises(EmailDeferred) as caught:
                deliver_email(outbox)
            self.assertEqual(caught.exception.category, "scheduled_delivery")
            sender.assert_not_called()
        self.preferences(cadence="daily", email=True, paused=True)
        self.assertEqual(self.client.get("/api/me/notifications").json()["items"], [])
        self.assertEqual(select_matches(account["id"])["selected"], 0)
        with base.get_conn() as conn:
            self.assertEqual(conn.execute("select state from email_outbox where id=%s", (outbox,)).fetchone()["state"], "cancelled")
            self.assertIsNotNone(conn.execute("select cancelled_at from notifications").fetchone()["cancelled_at"])

    def test_bilingual_preferences_keep_the_same_eligibility(self):
        user = self.register()
        with base.get_conn() as conn:
            snapshot = context(conn, user["id"])
        listing = Opportunity(category="job", title="Synthetic bilingual role", field="Law", city="Batumi",
                              student_eligibility="eligible", schedule="Part-time", languages=["English"])
        ka = Preferences(study_field="სამართალი", cities=["ბათუმი"], languages=["ინგლისური"], schedule="ნახევარი განაკვეთი",
                         hard_constraints=["city", "language", "schedule"])
        en = ka.model_copy(update={"study_field": "Law", "cities": ["Batumi"], "languages": ["English"], "schedule": "Part time"})
        first = rank(listing, snapshot.model_copy(update={"preferences": ka}))
        second = rank(listing, snapshot.model_copy(update={"preferences": en}))
        self.assertFalse(first["excluded"])
        self.assertEqual(first["score"], second["score"])

    def test_personal_search_does_not_present_base_only_listings_as_matches(self):
        user = self.register()
        preferences = user["preferences"] | {"study_field": "Unrelated field", "cities": [], "languages": [], "exploration": False}
        self.client.post("/api/me/preferences", json={"context_version": user["context_version"], "preferences": preferences}, headers=self.headers)
        self.fixture()
        self.assertEqual(self.client.get("/api/opportunities?personalized=true").json()["items"], [])
        self.assertEqual(len(self.client.get("/api/opportunities").json()["items"]), 1)
