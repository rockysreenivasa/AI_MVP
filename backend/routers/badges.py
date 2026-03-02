from fastapi import APIRouter, Depends

from backend.core.auth import get_current_user
from backend.models.badges import Badge, BadgeCheckRequest, BadgeCheckResponse
from backend.services import supabase_service

router = APIRouter(prefix="/api", tags=["badges"])

# Badge condition keys — matched against student stats
BADGE_CONDITIONS = {
    "first_pass":       lambda stats: stats["passed_tests"] >= 1,
    "five_sessions":    lambda stats: stats["total_sessions"] >= 5,
    "ten_sessions":     lambda stats: stats["total_sessions"] >= 10,
    "streak_5":         lambda stats: stats["streak"] >= 5,
    "perfect_score":    lambda stats: stats["last_score"] == 100,
}


@router.get("/badges", response_model=list[dict])
async def get_badges(user: dict = Depends(get_current_user)):
    """Return all badges earned by the current student."""
    return supabase_service.get_student_badges(user["id"])


@router.post("/badges/check", response_model=BadgeCheckResponse)
async def check_badges(
    body: BadgeCheckRequest,
    user: dict = Depends(get_current_user),
):
    """
    Check all badge conditions against current student stats.
    Award any newly unlocked badges and return them.
    """
    user_id = user["id"]

    # Gather stats
    profile = supabase_service.get_profile(user_id) or {}
    passed_tests = supabase_service.count_passed_tests(user_id)
    total_sessions = supabase_service.count_sessions(user_id)
    streak = profile.get("streak_count", 0)

    # Get last test score for this session
    results = supabase_service.get_test_results(user_id)
    last_score = 0
    if results:
        last_score = results[0].get("score", 0)

    stats = {
        "passed_tests": passed_tests,
        "total_sessions": total_sessions,
        "streak": streak,
        "last_score": last_score,
    }

    # Get all badge definitions and already-earned badges
    all_badges = supabase_service.get_all_badges()
    earned = {b["badge_id"] for b in supabase_service.get_student_badges(user_id)}

    newly_awarded: list[Badge] = []
    for badge in all_badges:
        condition_key = badge.get("condition_key")
        if condition_key in BADGE_CONDITIONS and badge["id"] not in earned:
            if BADGE_CONDITIONS[condition_key](stats):
                awarded = supabase_service.award_badge(user_id, badge["id"])
                if awarded:
                    newly_awarded.append(
                        Badge(
                            id=badge["id"],
                            name=badge["name"],
                            emoji=badge["emoji"],
                            description=badge["description"],
                        )
                    )

    total = len(supabase_service.get_student_badges(user_id))
    return BadgeCheckResponse(newly_awarded=newly_awarded, total_badges=total)
