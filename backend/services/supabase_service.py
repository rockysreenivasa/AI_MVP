"""
Supabase service — single client instance used by all routers.
Uses the service role key so it can bypass RLS for server operations.
"""

from supabase import Client, create_client
from backend.core.config import settings

_client: Client = create_client(
    settings.supabase_url,
    settings.supabase_service_role_key,
)


def db() -> Client:
    """Return the Supabase client."""
    return _client


# ── Profiles ───────────────────────────────────────────────────────────────────
def get_profile(user_id: str) -> dict | None:
    res = _client.table("profiles").select("*").eq("id", user_id).single().execute()
    return res.data


def upsert_profile(user_id: str, grade: int) -> dict:
    res = (
        _client.table("profiles")
        .upsert({"id": user_id, "grade": grade})
        .execute()
    )
    return res.data[0] if res.data else {}


def update_streak(user_id: str, streak: int) -> None:
    from datetime import date
    _client.table("profiles").update(
        {"streak_count": streak, "last_active": date.today().isoformat()}
    ).eq("id", user_id).execute()


# ── Sessions ───────────────────────────────────────────────────────────────────
def create_session(user_id: str, topic: str, grade: int, explanation: str) -> dict:
    res = (
        _client.table("sessions")
        .insert(
            {
                "user_id": user_id,
                "topic": topic,
                "grade": grade,
                "explanation": explanation,
            }
        )
        .execute()
    )
    return res.data[0]


def get_sessions(user_id: str, limit: int = 10) -> list[dict]:
    res = (
        _client.table("sessions")
        .select("*")
        .eq("user_id", user_id)
        .order("created_at", desc=True)
        .limit(limit)
        .execute()
    )
    return res.data or []


# ── Practice Attempts ──────────────────────────────────────────────────────────
def save_practice_attempts(session_id: str, attempts: list[dict]) -> None:
    rows = [
        {
            "session_id": session_id,
            "question": a["question"],
            "student_answer": a.get("student_answer", ""),
            "is_correct": a.get("is_correct", False),
        }
        for a in attempts
    ]
    _client.table("practice_attempts").insert(rows).execute()


# ── Test Results ───────────────────────────────────────────────────────────────
def save_test_result(
    session_id: str, user_id: str, score: int, passed: bool, attempt_number: int = 1
) -> dict:
    res = (
        _client.table("test_results")
        .insert(
            {
                "session_id": session_id,
                "user_id": user_id,
                "score": score,
                "passed": passed,
                "attempts": attempt_number,
            }
        )
        .execute()
    )
    return res.data[0]


def get_test_results(user_id: str) -> list[dict]:
    res = (
        _client.table("test_results")
        .select("*, sessions(topic)")
        .eq("user_id", user_id)
        .order("created_at", desc=True)
        .limit(20)
        .execute()
    )
    return res.data or []


# ── Badges ─────────────────────────────────────────────────────────────────────
def get_all_badges() -> list[dict]:
    res = _client.table("badges").select("*").execute()
    return res.data or []


def get_student_badges(user_id: str) -> list[dict]:
    res = (
        _client.table("student_badges")
        .select("*, badges(name, emoji, description)")
        .eq("user_id", user_id)
        .execute()
    )
    return res.data or []


def award_badge(user_id: str, badge_id: str) -> dict | None:
    # Check not already awarded
    existing = (
        _client.table("student_badges")
        .select("id")
        .eq("user_id", user_id)
        .eq("badge_id", badge_id)
        .execute()
    )
    if existing.data:
        return None
    res = (
        _client.table("student_badges")
        .insert({"user_id": user_id, "badge_id": badge_id})
        .execute()
    )
    return res.data[0] if res.data else None


def count_passed_tests(user_id: str) -> int:
    res = (
        _client.table("test_results")
        .select("id", count="exact")
        .eq("user_id", user_id)
        .eq("passed", True)
        .execute()
    )
    return res.count or 0


def count_sessions(user_id: str) -> int:
    res = (
        _client.table("sessions")
        .select("id", count="exact")
        .eq("user_id", user_id)
        .execute()
    )
    return res.count or 0
