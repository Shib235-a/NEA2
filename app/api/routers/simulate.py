from fastapi import APIRouter, Request, Depends
from fastapi.templating import Jinja2Templates
from app.db.database import engine, SessionLocal
from sqlalchemy.orm import Session
from typing import Annotated
from app.models import Players,Teams,Saves



def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


db_dependency = Annotated[Session, Depends(get_db)]

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")

@router.get("/simulate/{save_id}")
async def simulate_page(save_id: int,request: Request,db: db_dependency):
    return templates.TemplateResponse("simulate.html", {"request":request,"save_id": save_id})

@rotuer.post("/simulate/startsimulation")
async def startsimulation(save_id:int,request:Request,db:db_dependency):
    save = db.Query(Saves).filter(Saves.id == save_id).first()
    return update_saves(db,save_id,save)
