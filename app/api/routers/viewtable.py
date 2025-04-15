from fastapi import APIRouter, Request, Depends
from fastapi.templating import Jinja2Templates
from app.models import LeagueTable,Saves
from app.db.database import engine, SessionLocal
from sqlalchemy.orm import Session
from typing import Annotated

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


db_dependency = Annotated[Session, Depends(get_db)]

router = APIRouter()

templates = Jinja2Templates(directory="app/templates")

@router.get("/viewtable/{save_id}")
async def get_page(save_id: int,db:db_dependency, request: Request):
    return templates.TemplateResponse("viewtable.html", {"request": request, "save_id": save_id})

@router.get("/gettable/{save_id}")
async def get_table(save_id: int,db:db_dependency,request:Request):
    save = db.query(Saves).filter(Saves.id == save_id).first()
    if not save:
        return {"error": "Save not found"}
    league_table = db.query(LeagueTable).filter(LeagueTable.Save == save_id).all()
    return {"league_table": league_table}