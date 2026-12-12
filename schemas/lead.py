
from datetime import datetime, timezone
from enum import Enum
from typing import Optional
from pydantic import BaseModel, ConfigDict, Field


# -------------------------
# ENUMS
# -------------------------

class LeadSource(str, Enum):
    INSTAGRAM = "instagram"
    WEBSITE = "website"


class LeadScore(str, Enum):
    HOT = "Hot"
    WARM = "Warm"
    COLD = "Cold"


class LeadStatus(str, Enum):
    NEW = "New"
    QUALIFYING = "Qualifying"
    SCORED = "Scored"
    FOLLOW_UP_SENT = "Follow-up Sent"
    HANDED_OVER = "Handed Over"
    CLOSED = "Closed"
    OPTED_OUT = "Opted-out"


# -------------------------
# BASE MODEL
# -------------------------

class Schema(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid"
    )


# -------------------------
# CONTACT INFORMATION
# -------------------------

class ContactInfo(Schema):
    name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None


# -------------------------
# INCOMING LEAD
# -------------------------

class IncomingLead(Schema):
    source: LeadSource  # INSTAGRAM = "instagram" , WEBSITE = "website" 
    message: str = Field(min_length=1)
    contact: ContactInfo = Field(default_factory=ContactInfo)
    event_id: str = Field(min_length=1)
    received_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


# -------------------------
# QUALIFICATION DATA
# -------------------------

class QualificationData(Schema):
    need: Optional[str] = None

    budget: Optional[float] = Field(default=None, ge=0)
    budget_currency: Optional[str] = None

    timeline: Optional[str] = None

    is_decision_maker: Optional[bool] = None
    decision_maker_role: Optional[str] = None

    company: Optional[str] = None
    location: Optional[str] = None

    contact: ContactInfo = Field(default_factory=ContactInfo)

    missing_fields: list[str] = Field(default_factory=list)
    clarifying_questions: list[str] = Field(default_factory=list)


# -------------------------
# SCORING RESULT
# -------------------------

class ScoringResult(Schema):
    score: LeadScore
    reason: str = Field(min_length=1)

    confidence: float = Field(ge=0, le=1)

    signals: list[str] = Field(default_factory=list)


# -------------------------
# ACTIVITY HISTORY
# -------------------------

class ActivityEvent(Schema):
    event_type: str
    description: str

    timestamp: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    model_version: Optional[str] = None
    prompt_version: Optional[str] = None


# -------------------------
# COMPLETE CRM RECORD
# -------------------------

class LeadRecord(Schema):
    id: str

    source: LeadSource
    source_event_id: str

    original_message: str
    contact: ContactInfo

    qualification: Optional[QualificationData] = None
    scoring: Optional[ScoringResult] = None

    status: LeadStatus = LeadStatus.NEW

    owner: Optional[str] = None

    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    updated_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    activity_history: list[ActivityEvent] = Field(
        default_factory=list
    )
