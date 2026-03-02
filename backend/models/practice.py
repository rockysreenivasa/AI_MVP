from pydantic import BaseModel, Field


class PracticeRequest(BaseModel):
    topic: str = Field(..., min_length=2, max_length=200)
    grade: int = Field(..., ge=6, le=12)
    session_id: str
    count: int = Field(default=3, ge=1, le=5)


class PracticeProblem(BaseModel):
    question: str
    answer: str
    hint: str
    difficulty: str


class PracticeResponse(BaseModel):
    problems: list[PracticeProblem]
    session_id: str
