from fastapi import Request, HTTPException, Depends
from fastapi.security import APIKeyHeader
from sqlalchemy.orm import Session
from app.models.db import get_db
from app.services.auth import validate_api_key, check_quota

API_KEY_HEADER = APIKeyHeader(name="X-API-Key", auto_error=False)


async def require_api_key(
    request: Request,
    api_key: str = Depends(API_KEY_HEADER),
    db: Session = Depends(get_db)
):
    if not api_key:
        raise HTTPException(
            status_code=401,
            detail="Missing API key. Pass it in X-API-Key header."
        )

    key_obj = validate_api_key(db, api_key)

    if not key_obj:
        raise HTTPException(
            status_code=401,
            detail="Invalid or inactive API key."
        )

    if not check_quota(db, key_obj):
        raise HTTPException(
            status_code=429,
            detail=f"Monthly quota of {key_obj.monthly_quota} tokens exceeded."
        )

    # Attach to request state so routes can access it
    request.state.api_key = key_obj
    request.state.db = db
    return key_obj