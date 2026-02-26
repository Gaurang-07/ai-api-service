import json
from app.services.cache import client  # reuse redis client

SESSION_TTL = 3600  # 1 hour

def get_session_key(session_id: str) -> str:
    return f"session:{session_id}"

def get_history(session_id: str) -> list:
    key = get_session_key(session_id)
    data = client.get(key)
    if data:
        return json.loads(data)
    return []

def add_to_history(session_id: str, role: str, content: str):
    key = get_session_key(session_id)
    history = get_history(session_id)
    history.append({"role": role, "content": content})
    
    # Keep last 20 messages to avoid token overflow
    if len(history) > 20:
        history = history[-20:]
    
    client.setex(key, SESSION_TTL, json.dumps(history))

def clear_history(session_id: str):
    key = get_session_key(session_id)
    client.delete(key)
    return {"message": f"Session {session_id} cleared"}

def get_session_stats(session_id: str) -> dict:
    history = get_history(session_id)
    return {
        "session_id": session_id,
        "message_count": len(history),
        "messages": history
    }