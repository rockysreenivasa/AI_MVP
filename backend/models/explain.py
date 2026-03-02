from pydantic import BaseModel, Field


class ExplainRequest(BaseModel):
    query: str = Field(..., min_length=3, max_length=500)
    grade: int = Field(..., ge=6, le=12)
    session_id: str | None = None  # pass existing session ID to append
