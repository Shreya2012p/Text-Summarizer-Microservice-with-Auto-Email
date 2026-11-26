from pydantic import BaseModel, EmailStr, Field, field_validator

class SummarizeRequest(BaseModel):
    text: str = Field(min_length=50, max_length=20000)
    recipient_email: EmailStr | None = None
    send_email: bool = True

    @field_validator("text")
    @classmethod
    def validate_text(cls, value):
        value = value.strip()
        if len(value) < 50:
            raise ValueError("Please enter at least 50 non-space characters.")
        return value

class SummaryResult(BaseModel):
    headline: str
    bullets: list[str]
    summary_text: str
    retrieved_terms: list[str] = []

class SummarizeResponse(BaseModel):
    success: bool
    summary: SummaryResult
    email_status: str
    email_detail: str
