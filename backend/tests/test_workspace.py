"""Real DB checks for saved-profile search and opt-in notification journeys."""
from unittest.mock import patch

import test_api as base
from app.contracts import NotificationPreferences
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

    def test_inbox_frequency_is_persisted_rescheduled_and_deduplicated(self):
        account = self.register()
        self.fixture()
        self.assertEqual(select_matches(account["id"])["status"], "paused")
        self.preferences(cadence="instant")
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
