from fastapi import APIRouter, Depends, HTTPException

from backend.core.auth import get_current_user
from backend.models.test import (
    TestEvaluateRequest,
    TestEvaluateResponse,
    TestGenerateRequest,
    TestGenerateResponse,
    TestQuestion,
    QuestionResult,
)
from backend.services import claude_service, prompt_templates, supabase_service

router = APIRouter(prefix="/api/test", tags=["test"])


@router.post("/generate", response_model=TestGenerateResponse)
async def generate_test(
    body: TestGenerateRequest,
    user: dict = Depends(get_current_user),
):
    """Generate a 5-question mini-test for the session topic."""
    system = prompt_templates.test_system(body.grade)
    user_msg = prompt_templates.test_user(body.topic)

    try:
        raw = await claude_service.complete_json(system, user_msg)
    except ValueError as e:
        raise HTTPException(status_code=502, detail=str(e))

    questions = []
    for item in (raw if isinstance(raw, list) else []):
        questions.append(
            TestQuestion(
                question=item.get("question", ""),
                correct_answer=item.get("correct_answer", ""),
                solution_steps=item.get("solution_steps", []),
                type=item.get("type", "short_answer"),
            )
        )

    return TestGenerateResponse(questions=questions, session_id=body.session_id)


@router.post("/evaluate", response_model=TestEvaluateResponse)
async def evaluate_test(
    body: TestEvaluateRequest,
    user: dict = Depends(get_current_user),
):
    """Evaluate student answers, save result to Supabase, return score + feedback."""
    system = prompt_templates.evaluate_system()
    user_msg = prompt_templates.evaluate_user(
        [a.model_dump() for a in body.answers]
    )

    try:
        raw = await claude_service.complete_json(system, user_msg)
    except ValueError as e:
        raise HTTPException(status_code=502, detail=str(e))

    score = int(raw.get("score", 0))
    passed = bool(raw.get("passed", False))
    encouragement = raw.get("encouragement", "Keep going!")

    results = [
        QuestionResult(
            question_index=r.get("question_index", i),
            is_correct=bool(r.get("is_correct", False)),
            feedback=r.get("feedback", ""),
        )
        for i, r in enumerate(raw.get("results", []))
    ]

    # Persist result
    supabase_service.save_test_result(
        session_id=body.session_id,
        user_id=user["id"],
        score=score,
        passed=passed,
        attempt_number=body.attempt_number,
    )

    # Update streak if passed
    if passed:
        profile = supabase_service.get_profile(user["id"])
        current_streak = (profile or {}).get("streak_count", 0)
        supabase_service.update_streak(user["id"], current_streak + 1)

    return TestEvaluateResponse(
        results=results,
        score=score,
        passed=passed,
        encouragement=encouragement,
        session_id=body.session_id,
    )
