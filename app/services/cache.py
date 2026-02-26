import redis
import hashlib
import json
from app.config import settings

client = redis.from_url(settings.redis_url, decode_responses=True)
CACHE_TTL = 3600  # 1 hour

def make_cache_key(prompt: str, model: str) -> str:
    raw = f"{model}:{prompt}"
    return "llm_cache:" + hashlib.sha256(raw.encode()).hexdigest()

def get_cached_response(prompt: str, model: str):
    key = make_cache_key(prompt, model)
    cached = client.get(key)
    if cached:
        return json.loads(cached)
    return None

def set_cached_response(prompt: str, model: str, response: dict):
    key = make_cache_key(prompt, model)
    client.setex(key, CACHE_TTL, json.dumps(response))