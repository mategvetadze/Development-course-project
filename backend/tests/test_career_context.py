"""Small implementation-boundary checks, not the independent audit campaign."""
from datetime import datetime, timezone
import io
import zipfile
from unittest.mock import patch
from uuid import uuid4

from cryptography.fernet import Fernet
from fastapi.testclient import TestClient
from psycopg.types.json import Jsonb

import test_api as base
from app.ai import validate_grounded
from app.contracts import NotificationPreferences, SemanticMatch, VacancySummary
from app.notifications import next_delivery, select_matches, deliver_email
from app.sources import ingest, seed_registry
from app.connectors import Listing
from app.contracts import Opportunity
from app.summaries import summarize_job
from app.recommendations import search_catalog

HEADERS = {"X-Requested-With": "CareerCards"}


class CareerBoundaries(base.DatabaseTestCase):
    def register(self, client=None, email="career@example.test"):
        result = (client or self.client).post("/api/account/register", json={"email":email,"password":"synthetic-password"})
        self.assertEqual(result.status_code,200,result.text)
        return result.json()

    def vacancy(self):
        data = Opportunity(category="job",title="Mathematics tutor",description="Teach mathematics to secondary school students. Part-time schedule.",
            student_eligibility="eligible",deadline="2027-12-31",deadline_precision="day")
        with base.get_conn() as conn:
            seed_registry(conn)
            source = conn.execute("select * from sources where id='hr-ge'").fetchone()
            identity = uuid4().hex
            return ingest(conn,source,Listing(identity,"https://www.hr.ge/announcement/"+identity,data.description,data,structured=True))[0]

    def profile(self, user):
        result = self.client.post("/api/me/preferences",headers=HEADERS,json={"context_version":user["context_version"],"preferences":{
            "study_field":"Computer Science","career_preferences":"I want to work as a mathematics tutor", "desired_roles":["tutor"],
            "preference_modes":{"city":"any"}}})
        self.assertEqual(result.status_code,200,result.text)
        return result.json()

    def test_manual_search_context_feedback_and_ownership(self):
        user = self.profile(self.register())
        vacancy = self.vacancy()
        response = self.client.post("/api/me/searches",headers=HEADERS)
        self.assertEqual(response.status_code,200,response.text)
        result = response.json()
        self.assertEqual(result["retrieval"],"collected_catalog")
        self.assertEqual(result["items"][0]["id"],str(vacancy))
        self.assertEqual(result["items"][0]["match"]["classification"],"potential")
        other = TestClient(base.app,raise_server_exceptions=False)
        self.addCleanup(other.close)
        self.register(other,"other-career@example.test")
        self.assertEqual(other.get("/api/me/searches/"+result["search_id"]).status_code,404)
        rejected = self.client.post(f"/api/opportunities/{vacancy}/feedback",headers=HEADERS,json={
            "event_id":str(uuid4()),"action":"dismiss","reason":"location","notes":"I cannot travel this month"})
        self.assertEqual(rejected.status_code,200,rejected.text)
        again = self.client.post("/api/me/searches",headers=HEADERS)
        self.assertTrue(again.json()["no_results"])
        with base.get_conn() as conn:
            saved = conn.execute("select notes,vacancy_context from feedback_events where user_id=%s",(user["id"],)).fetchone()
            self.assertEqual(saved["vacancy_context"]["revision"],1)
            self.assertEqual(saved["notes"],"I cannot travel this month")

    def test_cv_encrypted_reused_and_deleted(self):
        user = self.register()
        output = io.BytesIO()
        with zipfile.ZipFile(output,"w",zipfile.ZIP_DEFLATED) as archive:
            archive.writestr("[Content_Types].xml","<Types/>")
            archive.writestr("word/document.xml",'<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body><w:p><w:r><w:t>Python and SQL developer. English language studies and mathematics tutoring experience.</w:t></w:r></w:p></w:body></w:document>')
        mime = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
        with patch.dict("os.environ",TOKEN_ENCRYPTION_KEY=Fernet.generate_key().decode()):
            base.get_settings.cache_clear()
            response = self.client.post("/api/me/cv",headers={**HEADERS,"Content-Type":mime},content=output.getvalue())
            self.assertEqual(response.status_code,200,response.text)
            self.assertEqual(response.json()["status"],"ready",response.text)
            repeated = self.client.post("/api/me/cv",headers={**HEADERS,"Content-Type":mime},content=output.getvalue())
            self.assertTrue(repeated.json()["reused"])
            with base.get_conn() as conn:
                row = conn.execute("select * from cv_documents where user_id=%s",(user["id"],)).fetchone()
                self.assertNotIn("developer",row["encrypted_text"])
            from pypdf import PdfWriter
            from pypdf.generic import DictionaryObject,NameObject,DecodedStreamObject
            pdf = PdfWriter()
            page = pdf.add_blank_page(width=612,height=792)
            page[NameObject("/Resources")] = DictionaryObject({NameObject("/Font"):DictionaryObject({NameObject("/F1"):DictionaryObject({
                NameObject("/Type"):NameObject("/Font"),NameObject("/Subtype"):NameObject("/Type1"),NameObject("/BaseFont"):NameObject("/Helvetica")})})})
            stream = DecodedStreamObject()
            stream.set_data(b"BT /F1 12 Tf 50 700 Td (Python developer with mathematics tutoring and English language studies.) Tj ET")
            page[NameObject("/Contents")] = stream
            buffer = io.BytesIO()
            pdf.write(buffer)
            parsed_pdf = self.client.post("/api/me/cv",headers={**HEADERS,"Content-Type":"application/pdf"},content=buffer.getvalue())
            self.assertEqual(parsed_pdf.status_code,200,parsed_pdf.text)
            self.assertEqual(parsed_pdf.json()["status"],"ready",parsed_pdf.text)
            self.assertEqual(self.client.delete("/api/me/cv",headers=HEADERS).status_code,200)
            self.assertEqual(self.client.get("/api/me/cv").json()["status"],"absent")
        base.get_settings.cache_clear()

    def test_grounding_summary_and_notification_boundary(self):
        user = self.profile(self.register())
        vacancy = self.vacancy()
        quote = "Teach mathematics to secondary school students."
        summary = VacancySummary(opportunity_id=vacancy,language="en",overview={"text":"Teach mathematics.","quote":quote})
        with base.get_conn() as conn:
            row = conn.execute("select * from opportunities where id=%s",(vacancy,)).fetchone()
        validate_grounded(summary,{"opportunity":row["data"],"language":"en"},"summary",vacancy)
        with self.assertRaises(ValueError):
            validate_grounded(SemanticMatch(opportunity_id=vacancy,fit="strong",reasons=[{"text":"Good match","quote":"invented salary"}],user_quotes=["tutor"]),
                {"opportunity":row["data"],"context":{"roles":"tutor"}},"semantic",vacancy)
        pending = self.client.get(f"/api/opportunities/{vacancy}/summary?language=en").json()
        self.assertEqual(pending["status"],"pending")
        with base.get_conn() as conn:
            job = conn.execute("select * from jobs where kind='summary' and payload->>'language'='en'").fetchone()
        with patch("app.summaries.generate",return_value=summary):
            self.assertEqual(summarize_job(job)["status"],"ready")
        self.assertEqual(self.client.get(f"/api/opportunities/{vacancy}/summary?language=en").json()["status"],"ready")
        with base.get_conn() as conn:
            conn.execute("update users set email_verified=true,notification_preferences=%s where id=%s",
                (Jsonb({"cadence":"instant","threshold":50,"inbox":True,"email":True,"quiet_start":0,"quiet_end":0}),user["id"]))
        self.assertEqual(select_matches(user["id"])["selected"],1)
        self.assertEqual(select_matches(user["id"])["selected"],0)
        with base.get_conn() as conn:
            outbox = conn.execute("select id from email_outbox where purpose='match'").fetchone()
        with patch("app.notifications.transport_status",return_value={"configured":True}), patch("app.notifications._send",return_value="synthetic-provider-id"), patch.dict("os.environ",EMAIL_FROM="sender@example.test",TOKEN_ENCRYPTION_KEY=Fernet.generate_key().decode()):
            base.get_settings.cache_clear()
            self.assertEqual(deliver_email(outbox["id"])["status"],"accepted")
        base.get_settings.cache_clear()
        due = next_delivery(NotificationPreferences(daily_time="14:30",quiet_start=0,quiet_end=0),datetime(2026,12,17,8,tzinfo=timezone.utc))
        self.assertEqual(due,datetime(2026,12,17,10,30,tzinfo=timezone.utc))

    def test_semantic_job_keeps_candidate_budget_on_resume(self):
        user = self.profile(self.register())
        self.vacancy()
        self.vacancy()
        response = self.client.post("/api/me/preferences",headers=HEADERS,json={"context_version":user["context_version"],"preferences":{"ai_personalization":True}})
        self.assertEqual(response.status_code,200,response.text)
        user = response.json()
        with base.get_conn() as conn:
            job = conn.execute("""update jobs set state='running' where kind='rank' and payload->>'user_id'=%s
                and payload->>'context_version'=%s returning *""", (user["id"],str(user["context_version"]))).fetchone()

        def bounded_model(role,payload,*args,**kwargs):
            result = SemanticMatch(opportunity_id=payload["opportunity_id"],fit="potential",user_quotes=["tutor"],
                reasons=[{"text":"Mathematics teaching relates to the requested tutoring role.","quote":"Teach mathematics to secondary school students."}])
            validate_grounded(result,payload,role,payload["opportunity_id"])
            return result

        with patch.dict("os.environ",SEMANTIC_CANDIDATES="1"),patch("app.recommendations.generate",side_effect=bounded_model) as model:
            base.get_settings.cache_clear()
            search_catalog(user["id"],job=job)
            with base.get_conn() as conn:
                resumed = conn.execute("select * from jobs where id=%s",(job["id"],)).fetchone()
                results = conn.execute("select result from recommendation_results where user_id=%s and context_version=%s",(user["id"],user["context_version"])).fetchall()
            self.assertEqual(len(resumed["checkpoint"]["semantic_candidate_ids"]),1)
            self.assertEqual(sum(row["result"]["ai_status"]=="ready" for row in results),1)
            search_catalog(user["id"],job=resumed)
            self.assertEqual(model.call_count,1)
        base.get_settings.cache_clear()
