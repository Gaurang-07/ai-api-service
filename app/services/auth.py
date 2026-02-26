import uuid
import hashlib
from datetime import datetime
from sqlalchemy.orm import Session
from app.models.db import APIKey, UsageRecord


def generate_api_key() -> str:
    return "sk-" + uuid.uuid4().hex + uuid.uuid4().hex


def create_api_key(db: Session, name: str, email: str, monthly_quota: int = 10000) -> APIKey:
    key = generate_api_key()
    api_key = APIKey(
        key=key,
        name=name,
        email=email,
        monthly_quota=monthly_quota
    )
    db.add(api_key)
    db.commit()
    db.refresh(api_key)
    return api_key


def validate_api_key(db: Session, key: str) -> APIKey | None:
    api_key = db.query(APIKey).filter_by(key=key, is_active=True).first()
    return api_key


def get_current_usage(db: Session, api_key_id: int) -> UsageRecord:
    month = datetime.utcnow().strftime("%Y-%m")
    record = db.query(UsageRecord).filter_by(
        api_key_id=api_key_id,
        month=month
    ).first()
    if not record:
        record = UsageRecord(api_key_id=api_key_id, month=month)
        db.add(record)
        db.commit()
        db.refresh(record)
    return record


def check_quota(db: Session, api_key: APIKey) -> bool:
    usage = get_current_usage(db, api_key.id)
    return usage.total_tokens < api_key.monthly_quota


def update_usage(db: Session, api_key_id: int, tokens: int, cached: bool = False):
    month = datetime.utcnow().strftime("%Y-%m")
    record = db.query(UsageRecord).filter_by(
        api_key_id=api_key_id,
        month=month
    ).first()
    if not record:
        record = UsageRecord(api_key_id=api_key_id, month=month)
        db.add(record)

    record.total_tokens += tokens
    record.total_requests += 1
    if cached:
        record.cached_requests += 1
    db.commit()