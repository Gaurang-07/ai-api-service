from fastapi import APIRouter, Request, Depends
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from typing import Optional
import uuid
from app.services.llm import stream_llm_response
from app.services.memory import clear_history, get_session_stats
from app.middleware.rate_limit import limiter
from app.middleware.auth import require_api_key

router = APIRouter()


class ChatRequest(BaseModel):
    prompt: str
    system_prompt: str = "You are a helpful assistant."
    session_id: Optional[str] = None  # if None, stateless request


@router.post("/chat")
@limiter.limit("20/minute")
async def chat(
    request: Request,
    body: ChatRequest,
    key_obj=Depends(require_api_key)
):
    # Auto-generate session_id if not provided but user wants memory
    session_id = body.session_id

    return StreamingResponse(
        stream_llm_response(
            prompt=body.prompt,
            system_prompt=body.system_prompt,
            api_key_id=key_obj.id,
            db=request.state.db,
            session_id=session_id
        ),
        media_type="text/event-stream"
    )


@router.delete("/session/{session_id}")
async def clear_session(
    session_id: str,
    key_obj=Depends(require_api_key)
):
    return clear_history(session_id)


@router.get("/session/{session_id}")
async def get_session(
    session_id: str,
    key_obj=Depends(require_api_key)
):
    return get_session_stats(session_id)