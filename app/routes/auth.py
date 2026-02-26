from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel, EmailStr
from app.models.db import get_db, APIKey
from app.services.auth import create_api_key, get_current_usage

router = APIRouter()


class RegisterRequest(BaseModel):
    name: str
    email: str
    monthly_quota: int = 10000


class RegisterResponse(BaseModel):
    api_key: str
    name: str
    email: str
    monthly_quota: int
    message: str


@router.post("/auth/register", response_model=RegisterResponse)
def register(body: RegisterRequest, db: Session = Depends(get_db)):
    # Check if email already registered
    existing = db.query(APIKey).filter_by(email=body.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered.")

    key_obj = create_api_key(
        db=db,
        name=body.name,
        email=body.email,
        monthly_quota=body.monthly_quota
    )
    return RegisterResponse(
        api_key=key_obj.key,
        name=key_obj.name,
        email=key_obj.email,
        monthly_quota=key_obj.monthly_quota,
        message="Save this API key — it won't be shown again!"
    )


@router.get("/auth/usage")
def get_usage(db: Session = Depends(get_db), api_key: str = None):
    from fastapi import Header
    raise HTTPException(status_code=400, detail="Pass X-API-Key header")


@router.get("/auth/usage/me")
def get_my_usage(
    db: Session = Depends(get_db),
    key_obj=Depends(__import__('app.middleware.auth', fromlist=['require_api_key']).require_api_key)
):
    usage = get_current_usage(db, key_obj.id)
    return {
        "email": key_obj.email,
        "name": key_obj.name,
        "month": usage.month,
        "total_tokens_used": usage.total_tokens,
        "monthly_quota": key_obj.monthly_quota,
        "tokens_remaining": key_obj.monthly_quota - usage.total_tokens,
        "total_requests": usage.total_requests,
        "cached_requests": usage.cached_requests,
        "quota_used_percent": round((usage.total_tokens / key_obj.monthly_quota) * 100, 2)
    }