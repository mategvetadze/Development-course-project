"""Versioned runtime contracts. Historical five-card contracts stay in schemas.py."""
from datetime import date, datetime
from typing import Literal
from uuid import UUID
import re

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

Category = Literal["job", "internship", "course", "hackathon"]
Eligibility = Literal["eligible", "ineligible", "unknown"]
Precision = Literal["day", "month_day", "month", "relative", "unknown"]


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True, hide_input_in_errors=True)


class Fact(StrictModel):
    value: str = Field(max_length=500)
    evidence_id: str = Field(max_length=80)
    quote: str = Field(min_length=1, max_length=800)


class Opportunity(StrictModel):
    schema_version: Literal["opportunity.v1"] = "opportunity.v1"
    category: Category
    title: str = Field(min_length=2, max_length=300)
    organization: str | None = Field(default=None, max_length=200)
    field: str | None = Field(default=None, max_length=120)
    city: str | None = Field(default=None, max_length=120)
    workplace: Literal["remote", "hybrid", "onsite", "unknown"] = "unknown"
    schedule: str | None = Field(default=None, max_length=300)
    languages: list[str] = Field(default_factory=list, max_length=10)
    skills: list[str] = Field(default_factory=list, max_length=30)
    experience: str | None = Field(default=None, max_length=500)
    experience_years: float | None = Field(default=None, ge=0, le=60)
    student_eligibility: Eligibility = "unknown"
    eligibility_text: str | None = Field(default=None, max_length=800)
    salary: str | None = Field(default=None, max_length=300)
    salary_min_gel: int | None = Field(default=None, ge=0, le=1000000)
    fee: str | None = Field(default=None, max_length=300)
    is_free: bool | None = None
    prize: str | None = Field(default=None, max_length=300)
    topic: str | None = Field(default=None, max_length=300)
    prerequisites: str | None = Field(default=None, max_length=800)
    published_date: date | None = None
    deadline: date | None = None
    deadline_raw: str | None = Field(default=None, max_length=300)
    deadline_precision: Precision = "unknown"
    start_date: date | None = None
    event_end_date: date | None = None
    description: str = Field(default="", max_length=12000)
    facts: dict[str, Fact] = Field(default_factory=dict, max_length=40)
    review_flags: list[str] = Field(default_factory=list, max_length=30)

    @model_validator(mode="after")
    def category_facts(self):
        if self.category in ("course", "hackathon") and (self.salary is not None or self.salary_min_gel is not None):
            raise ValueError("Learning/event money must use fee/prize, never salary")
        if self.category in ("job", "internship") and (self.fee is not None or self.prize is not None):
            raise ValueError("Employment money must use salary")
        if self.deadline and self.deadline_precision != "day":
            raise ValueError("A normalized deadline requires day precision")
        if self.deadline_precision == "day" and self.deadline is None:
            raise ValueError("Day precision requires a full date")
        return self


class OpportunityEvidence(StrictModel):
    source_id: str = Field(max_length=100)
    external_id: str = Field(max_length=500)
    evidence_id: str = Field(max_length=80)
    url: str = Field(max_length=2000)
    fetched_at: datetime
    content_hash: str = Field(pattern=r"^[a-f0-9]{64}$")
    text: str = Field(min_length=20, max_length=20000)
    language: Literal["ka", "en", "mixed"] = "mixed"


class Preferences(StrictModel):
    study_field: str = Field(default="", max_length=120)
    skills: list[str] = Field(default_factory=list, max_length=30)
    experience_years: float = Field(default=0, ge=0, le=60)
    student_status: Literal["student", "graduate", "other"] = "student"
    cities: list[str] = Field(default_factory=lambda: ["ქუთაისი"], max_length=10)
    workplaces: list[Literal["remote", "hybrid", "onsite"]] = Field(default_factory=list, max_length=3)
    schedule: str = Field(default="", max_length=200)
    languages: list[str] = Field(default_factory=lambda: ["ქართული"], max_length=10)
    salary_min_gel: int | None = Field(default=None, ge=0, le=1000000)
    preferred_employers: list[str] = Field(default_factory=list, max_length=20)
    categories: list[Category] = Field(default_factory=lambda: ["job", "internship"], min_length=1, max_length=4)
    interests: list[str] = Field(default_factory=list, max_length=20)
    hard_constraints: list[Literal["city", "workplace", "schedule", "experience", "salary", "language", "student"]] = Field(default_factory=list, max_length=7)
    exploration: bool = True
    ai_personalization: bool = False

    @field_validator("skills", "cities", "languages", "preferred_employers", "interests")
    @classmethod
    def bounded_items(cls, values):
        if any(not value.strip() or len(value) > 120 or re.search(r"[\w.+-]+@[\w.-]+\.[a-zA-Z]{2,}|https?://|\+?\d[\d ()-]{7,}", value) for value in values):
            raise ValueError("Use short preference labels without contact details or links")
        return list(dict.fromkeys(values))


class InferredPreference(StrictModel):
    dimension: Literal["field", "schedule", "salary", "workplace"]
    value: str = Field(max_length=200)
    weight: float = Field(ge=-0.25, le=0.25)
    event_id: UUID
    occurred_at: datetime


class UserPreferenceContext(StrictModel):
    schema_version: Literal["user-context.v1"] = "user-context.v1"
    user_id: UUID
    context_version: int = Field(ge=1)
    preferences: Preferences
    inferred: list[InferredPreference] = Field(default_factory=list, max_length=30)
    recent_notification_ids: list[UUID] = Field(default_factory=list, max_length=30)


class RankingExplanation(StrictModel):
    opportunity_id: UUID
    reasons: list[str] = Field(max_length=4)
    caveats: list[str] = Field(max_length=4)
    evidence_ids: list[str] = Field(max_length=10)

    @field_validator("reasons", "caveats")
    @classmethod
    def short_explanations(cls, values):
        if any(len(value) > 240 for value in values):
            raise ValueError("Explanations must be concise")
        return values


class FeedbackIn(StrictModel):
    event_id: UUID
    action: Literal["save", "unsave", "dismiss", "restore", "open_original", "helpful", "not_helpful"]
    reason: Literal["not_my_field", "not_eligible", "hours", "pay", "not_interested", "other"] | None = None


class NotificationPreferences(StrictModel):
    inbox: bool = True
    email: bool = False
    cadence: Literal["instant", "daily", "digest"] = "daily"
    quiet_start: int = Field(default=22, ge=0, le=23)
    quiet_end: int = Field(default=9, ge=0, le=23)
    threshold: int = Field(default=55, ge=0, le=100)
    max_per_day: int = Field(default=3, ge=1, le=10)
    paused: bool = False


def legacy_card(opportunity: Opportunity) -> dict:
    """Explicit curator adapter: legacy non-null columns cannot express unknowns."""
    if opportunity.category not in ("job", "internship"):
        raise ValueError("Five-card publication accepts jobs/internships only")
    if opportunity.student_eligibility == "unknown" or opportunity.deadline is None:
        raise ValueError("Curator must verify eligibility and an exact deadline before legacy publication")
    return dict(role=opportunity.title, company=opportunity.organization or "Not stated",
                field=opportunity.field or "Other", students_ok=opportunity.student_eligibility == "eligible",
                experience=opportunity.experience or "Not stated", hours=opportunity.schedule or "Not stated",
                pay=opportunity.salary or "Pay: not stated", deadline=opportunity.deadline.isoformat())
