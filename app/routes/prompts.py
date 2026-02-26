from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel
from app.models.db import PromptTemplate, get_db

router = APIRouter()

class PromptCreate(BaseModel):
    name: str
    template: str

@router.post("/prompts")
def create_prompt(body: PromptCreate, db: Session = Depends(get_db)):
    existing = db.query(PromptTemplate).filter_by(name=body.name).first()
    if existing:
        existing.template = body.template
        existing.version += 1
        db.commit()
        return {"message": "updated", "version": existing.version}
    
    prompt = PromptTemplate(name=body.name, template=body.template)
    db.add(prompt)
    db.commit()
    return {"message": "created", "version": 1}

@router.get("/prompts/{name}")
def get_prompt(name: str, db: Session = Depends(get_db)):
    prompt = db.query(PromptTemplate).filter_by(name=name).first()
    if not prompt:
        return {"error": "Prompt not found"}
    return {"name": prompt.name, "version": prompt.version, "template": prompt.template}

@router.get("/prompts")
def list_prompts(db: Session = Depends(get_db)):
    prompts = db.query(PromptTemplate).all()
    return [{"name": p.name, "version": p.version} for p in prompts]