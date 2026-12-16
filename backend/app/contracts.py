"""Versioned runtime contracts. Historical five-card contracts stay in schemas.py."""
from datetime import date, datetime
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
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
    responsibilities: list[str] = Field(default_factory=list, max_length=20)
    requirements: list[str] = Field(default_factory=list, max_length=20)
    benefits: list[str] = Field(default_factory=list, max_length=15)
    employment_type: str | None = Field(default=None, max_length=120)
    industry: str | None = Field(default=None, max_length=120)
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
    experience_years: float | None = Field(default=None, ge=0, le=60)
    student_status: Literal["student", "graduate", "other", "unknown"] = "unknown"
    cities: list[str] = Field(default_factory=list, max_length=10)
    workplaces: list[Literal["remote", "hybrid", "onsite"]] = Field(default_factory=list, max_length=3)
    schedule: str = Field(default="", max_length=200)
    languages: list[str] = Field(default_factory=list, max_length=10)
    salary_min_gel: int | None = Field(default=None, ge=0, le=1000000)
    preferred_employers: list[str] = Field(default_factory=list, max_length=20)
    categories: list[Category] = Field(default_factory=lambda: ["job", "internship"], min_length=1, max_length=4)
    interests: list[str] = Field(default_factory=list, max_length=20)
    hard_constraints: list[Literal["city", "workplace", "schedule", "experience", "salary", "language", "student"]] = Field(default_factory=list, max_length=7)
    exploration: bool = True
    ai_personalization: bool = False
    career_preferences: str = Field(default="", max_length=6000)
    desired_roles: list[str] = Field(default_factory=list, max_length=20)
    excluded_roles: list[str] = Field(default_factory=list, max_length=20)
    excluded_industries: list[str] = Field(default_factory=list, max_length=20)
    excluded_cities: list[str] = Field(default_factory=list, max_length=10)
    excluded_workplaces: list[Literal["remote", "hybrid", "onsite"]] = Field(default_factory=list, max_length=3)
    # Empty lists are unknown unless a dimension is explicitly marked any.
    preference_modes: dict[Literal["city", "workplace", "schedule", "salary", "language", "experience"], Literal["unknown", "any", "specific"]] = Field(default_factory=dict)
    strict_roles: bool = False
    education: str = Field(default="", max_length=1000)
    professional_context: str = Field(default="", max_length=2000)
    cv_ai_consent: bool = False

    @field_validator("skills", "cities", "languages", "preferred_employers", "interests", "desired_roles", "excluded_roles", "excluded_industries", "excluded_cities")
    @classmethod
    def bounded_items(cls, values):
        if any(not value.strip() or len(value) > 120 or re.search(r"[\w.+-]+@[\w.-]+\.[a-zA-Z]{2,}|https?://|\+?\d[\d ()-]{7,}", value) for value in values):
            raise ValueError("Use short preference labels without contact details or links")
        return list(dict.fromkeys(values))

    @model_validator(mode="after")
    def specific_preferences_have_values(self):
        values = {"city": self.cities, "workplace":self.workplaces, "schedule":self.schedule,
            "salary":self.salary_min_gel, "language":self.languages, "experience":self.experience_years}
        for dimension, mode in self.preference_modes.items():
            value = values[dimension]
            if mode == "specific" and (value is None or value == "" or value == []):
                raise ValueError("Specific preferences require a value")
        return self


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
    cv_facts: dict = Field(default_factory=dict)
    cv_text: str = Field(default="", max_length=30000, repr=False, exclude=True)
    recent_feedback: list[dict] = Field(default_factory=list, max_length=20)
    saved_opportunities: list[dict] = Field(default_factory=list, max_length=10)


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
    reason: Literal["not_my_field", "not_eligible", "hours", "pay", "not_interested", "other", "position", "industry", "location", "workplace", "experience"] | None = None
    notes: str | None = Field(default=None, max_length=1000)


class NotificationPreferences(StrictModel):
    inbox: bool = True
    email: bool = False
    cadence: Literal["instant", "daily", "digest"] = "daily"
    quiet_start: int = Field(default=22, ge=0, le=23)
    quiet_end: int = Field(default=9, ge=0, le=23)
    threshold: int = Field(default=55, ge=0, le=100)
    max_per_day: int = Field(default=3, ge=1, le=10)
    paused: bool = False
    daily_time: str = Field(default="09:00", pattern=r"^(?:[01]\d|2[0-3]):[0-5]\d$")
    timezone: str = Field(default="Asia/Tbilisi", max_length=80)

    @field_validator("timezone")
    @classmethod
    def valid_timezone(cls, value):
        try:
            ZoneInfo(value)
        except (ZoneInfoNotFoundError, ValueError):
            raise ValueError("Use an IANA timezone") from None
        return value


class GroundedStatement(StrictModel):
    text: str = Field(min_length=1, max_length=500)
    quote: str = Field(min_length=2, max_length=800)


class VacancySummary(StrictModel):
    opportunity_id: UUID
    language: Literal["ka", "en"]
    overview: GroundedStatement | None = None
    responsibilities: list[GroundedStatement] = Field(default_factory=list, max_length=6)
    requirements: list[GroundedStatement] = Field(default_factory=list, max_length=6)
    conditions: list[GroundedStatement] = Field(default_factory=list, max_length=6)
    benefits: list[GroundedStatement] = Field(default_factory=list, max_length=4)
    application: list[GroundedStatement] = Field(default_factory=list, max_length=3)
    missing_information: list[Literal["salary", "schedule", "location", "experience", "deadline"]] = Field(default_factory=list, max_length=5)


class SemanticMatch(StrictModel):
    opportunity_id: UUID
    fit: Literal["strong", "potential", "incompatible", "insufficient_information"]
    reasons: list[GroundedStatement] = Field(default_factory=list, max_length=3)
    caveats: list[GroundedStatement] = Field(default_factory=list, max_length=3)
    # Exact excerpts of the user's explicit context, not inferred qualifications.
    user_quotes: list[str] = Field(default_factory=list, max_length=3)

    @field_validator("user_quotes")
    @classmethod
    def short_quotes(cls, values):
        if any(len(value) < 2 or len(value) > 500 for value in values):
            raise ValueError("Bounded context evidence required")
        return values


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
