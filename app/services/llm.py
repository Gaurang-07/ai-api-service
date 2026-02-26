import time
import uuid
from sqlalchemy.orm import Session
from app.config import settings
from app.services.cache import get_cached_response, set_cached_response
from app.services.auth import update_usage
from app.services.memory import get_history, add_to_history
from app.services.model_router import stream_with_fallback
from app.models.db import RequestLog, SessionLocal


async def stream_llm_response(
    prompt: str,
    system_prompt: str = "You are a helpful assistant.",
    api_key_id: int = None,
    db: Session = None,
    session_id: str = None
):
    # Cache check for stateless requests
    if not session_id:
        cached = get_cached_response(prompt, settings.llm_model)
        if cached:
            print(f"📊 TRACE | cached=True | prompt={prompt[:50]}")
            if api_key_id and db:
                update_usage(db, api_key_id, tokens=0, cached=True)
            yield f"data: [CACHED] {cached['response']}\n\n"
            return

    # Build messages with history
    messages = [{"role": "system", "content": system_prompt}]

    if session_id:
        history = get_history(session_id)
        messages.extend(history)
        print(f"🧠 Session {session_id} | {len(history)} previous messages loaded")

    messages.append({"role": "user", "content": prompt})

    start_time = time.time()
    full_response = ""
    model_used = ""

    # Stream with automatic fallback
    async for chunk, is_final, model_name in stream_with_fallback(messages):
        if not is_final and chunk:
            full_response += chunk
            model_used = model_name
            yield f"data: {chunk}\n\n"

    latency_ms = (time.time() - start_time) * 1000
    total_tokens = len(prompt.split()) + len(full_response.split())

    # Save to memory
    if session_id:
        add_to_history(session_id, "user", prompt)
        add_to_history(session_id, "assistant", full_response)

    # Cache stateless responses
    if not session_id:
        set_cached_response(prompt, settings.llm_model, {"response": full_response})

    # Log to DB
    db_session = SessionLocal()
    try:
        log = RequestLog(
            api_key_id=api_key_id,
            prompt=prompt,
            response=full_response,
            model=model_used,
            prompt_tokens=0,
            completion_tokens=0,
            total_tokens=total_tokens,
            latency_ms=latency_ms,
            cached=False
        )
        db_session.add(log)
        db_session.commit()

        if api_key_id:
            update_usage(db_session, api_key_id, tokens=total_tokens, cached=False)
    finally:
        db_session.close()

    print(f"📊 TRACE | model={model_used} | latency={round(latency_ms)}ms | tokens={total_tokens}")
    yield f"data: [DONE - served by {model_used}]\n\n"
