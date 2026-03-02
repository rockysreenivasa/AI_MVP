from pydantic import BaseModel


class Badge(BaseModel):
    id: str
    name: str
    emoji: str
    description: str


class StudentBadge(BaseModel):
    badge_id: str
    earned_at: str
    badges: Badge | None = None


class BadgeCheckRequest(BaseModel):
    session_id: str


class BadgeCheckResponse(BaseModel):
    newly_awarded: list[Badge]
    total_badges: int
