from sqlalchemy.orm import Session
from app.models import Players, Teams, Matches, Saves, MatchEvents, LeagueTable,Transfers
from app.db.database import engine, SessionLocal
from fastapi import FastAPI, HTTPException, Depends, status, APIRouter
from pydantic import BaseModel
from typing import Annotated
import app.models as models
from app.schemas import PlayersBase, TeamsBase, MatchesBase, SavesBase, MatchEventsBase, LeagueTableBase, TransfersBase
from app.services.saves_service import *


router = APIRouter(prefix="/api/routers/saves", tags=["saves"])



def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


db_dependency = Annotated[Session, Depends(get_db)]

@router.post('/', status_code=status.HTTP_201_CREATED,response_model=SavesBase)
def create_save_route(save: SavesBase,db: db_dependency):
    return create_save(db,save)


@router.get("/get_saves")
def read_saves_route(db: Session = Depends(get_db)):
    return get_saves(db)
    
@router.get('/{save_id}', status_code=status.HTTP_200_OK,response_model=SavesBase)
def get_save_route(save_id: int, db: db_dependency):
    save = get_save(db, save_id)
    if not save:
        raise HTTPException(status_code=404, detail="Save not found")
    return save

@router.delete('/{save_id}', status_code=status.HTTP_200_OK)
def delete_save_route(save_id: int, db: db_dependency):
    return delete_save(db, save_id)

@router.put('/{save_id}', status_code=status.HTTP_200_OK)
def update_save_route(save_id: int, save: SavesBase, db: db_dependency):
    return update_date(db, save_id, save)