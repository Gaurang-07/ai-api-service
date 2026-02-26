from fastapi import FastAPI
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from app.middleware.rate_limit import limiter
from app.routes import chat, prompts
from app.routes import auth
from app.models.db import init_db

app = FastAPI(title="AI API Service", version="2.0.0")

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

app.include_router(auth.router, prefix="/api/v1", tags=["Auth"])
app.include_router(chat.router, prefix="/api/v1", tags=["Chat"])
app.include_router(prompts.router, prefix="/api/v1", tags=["Prompts"])

@app.on_event("startup")
def startup():
    init_db()
    print("✅ Database initialized")

@app.get("/health")
def health():
    return {"status": "ok", "service": "ai-api-service", "version": "2.0.0"}