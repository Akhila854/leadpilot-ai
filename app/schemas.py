from typing import Any, Literal
from pydantic import BaseModel, Field, ConfigDict, field_validator

class LeadInput(BaseModel):
    model_config = ConfigDict(extra="allow")
    source: Literal["instagram", "website", "api"] = "api"
    external_id: str | None = None
    name: str | None = None
    email: str | None = None
    phone: str | None = None
    message: str = ""
    budget: float | None = None
    timeline: str | None = None
    consent: bool = False
    metadata: dict[str, Any] = Field(default_factory=dict)

    @field_validator("email")
    @classmethod
    def validate_email(cls, value):
        if value:
            value = value.strip().lower()
            if "@" not in value or value.startswith("@") or value.endswith("@"):
                raise ValueError("Invalid email address")
        return value

    @field_validator("phone")
    @classmethod
    def clean_phone(cls, value):
        return value.strip() if value else value

class Qualification(BaseModel):
    service: str | None = None
    intent: Literal["ready_to_buy", "requesting_quote", "researching", "general", "unknown"] = "unknown"
    budget: float | None = None
    timeline: str | None = None
    location: str | None = None
    confidence: float = Field(default=0.5, ge=0, le=1)
    opt_out: bool = False
    sensitive_flag: bool = False
    human_requested: bool = False
    summary: str = ""
    missing_information: list[str] = Field(default_factory=list)

class LeadScore(BaseModel):
    score: int = Field(ge=0, le=100)
    category: Literal["Hot", "Warm", "Cold"]
    components: dict[str, int]
    reasons: list[str]
    guardrails: list[str] = Field(default_factory=list)

class LeadResult(BaseModel):
    lead_id: int | None
    duplicate: bool
    source: str
    qualification: Qualification
    scoring: LeadScore
    action: str
    action_detail: str
    status: str
