from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse

from backend.core.auth import get_current_user
from backend.models.explain import ExplainRequest
from backend.services import claude_service, prompt_templates, supabase_service

router = APIRouter(prefix="/api", tags=["explain"])


@router.post("/explain")
async def explain(
    body: ExplainRequest,
    user: dict = Depends(get_current_user),
):
    """
    Stream a grade-appropriate explanation for the student's math query.
    Also creates a session record in Supabase and returns session_id in headers.
    """
    system = prompt_templates.explanation_system(body.grade)
    user_msg = prompt_templates.explanation_user(body.query)

    # Collect full explanation for DB storage while streaming to client
    full_text_parts: list[str] = []

    async def generate():
        async for chunk in claude_service.stream(system, user_msg):
            full_text_parts.append(chunk)
            yield chunk
        # After stream complete — save session to Supabase
        full_text = "".join(full_text_parts)
        supabase_service.create_session(
            user_id=user["id"],
            topic=_extract_topic(body.query),
            grade=body.grade,
            explanation=full_text,
        )

    return StreamingResponse(generate(), media_type="text/plain")


def _extract_topic(query: str) -> str:
    """Simple topic extraction — first 80 chars of query as topic label."""
    return query[:80].strip()
