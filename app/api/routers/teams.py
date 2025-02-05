from sqlalchemy.orm import Session
from app.models import Players, Teams, Matches, Saves, MatchEvents, LeagueTable,Transfers
from app.db.database import engine, SessionLocal
from fastapi import FastAPI, HTTPException, Depends, status, APIRouter
from pydantic import BaseModel
from typing import Annotated
import app.models as models
from app.schemas import PlayersBase, TeamsBase, MatchesBase, SavesBase, MatchEventsBase, LeagueTableBase, TransfersBase
from app.services.teams_service import *




router = APIRouter(prefix="/api/routers/teams", tags=["teams"])



def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


db_dependency = Annotated[Session, Depends(get_db)]

@router.post('/', status_code=status.HTTP_201_CREATED,response_model=TeamsBase)
def create_team_route(team: TeamsBase,db: db_dependency):
    return create_team(db,team)

@router.get("/get_teams")
def read_teams_route(db: Session = Depends(get_db)):
    return get_teams(db)
    
@router.get('/{team_id}', status_code=status.HTTP_200_OK,response_model=TeamsBase)
def get_team_route(team_id: int, db: db_dependency):
    team = get_team(db, team_id) 
    if not team:
        raise HTTPException(status_code=404, detail="Team not found")
    return team

@router.delete('/{team_id}', status_code=status.HTTP_200_OK)
def delete_team_route(team_id: int, db: db_dependency):
    return delete_teams(db, team_id)
