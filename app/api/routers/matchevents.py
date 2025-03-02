from sqlalchemy.orm import Session
from app.models import Players, Teams, Matches, Saves, MatchEvents, LeagueTable,Transfers
from app.db.database import engine, SessionLocal
from fastapi import FastAPI, HTTPException, Depends, status, APIRouter
from pydantic import BaseModel
from typing import Annotated
import app.models as models
from app.schemas import PlayersBase, TeamsBase, MatchesBase, SavesBase, MatchEventsBase, LeagueTableBase, TransfersBase
from app.services.matchevents_service import *




router = APIRouter(prefix='/matchevents', tags=['matchevents'])



def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


db_dependency = Annotated[Session, Depends(get_db)]

@router.post('/', status_code=status.HTTP_201_CREATED,response_model=MatchEventsBase)
def create_match_event_route(match_event: MatchEventsBase,db: db_dependency):
    return create_matchevent(db,match_event)
    
@router.get('/{match_event_id}', status_code=status.HTTP_200_OK,response_model=MatchEventsBase)
def get_match_event_route(match_event_id: int, db: db_dependency):
    match_event = get_matchevents(db, match_event_id)
    if not match_event:
        raise HTTPException(status_code=404, detail="Match Event not found")
    return match_event

@router.delete('/{match_event_id}', status_code=status.HTTP_200_OK)
def delete_match_event_route(match_event_id: int, db: db_dependency):
    return delete_matchevents(db, match_event_id)




