from sqlalchemy.orm import Session
from app.models import Players, Teams, Matches, Saves, MatchEvents, LeagueTable,Transfers
from app.db.database import engine, SessionLocal
from fastapi import FastAPI, HTTPException, Depends, status, APIRouter
from pydantic import BaseModel
from typing import Annotated
import app.models as models
from app.schemas import PlayersBase, TeamsBase, MatchesBase, SavesBase, MatchEventsBase, LeagueTableBase, TransfersBase
from app.services.matches_service import *




router = APIRouter(prefix='/matches', tags=['matches'])



def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


db_dependency = Annotated[Session, Depends(get_db)]

@router.post('/', status_code=status.HTTP_201_CREATED,response_model=MatchesBase)
def create_match_route(match: MatchesBase,db: db_dependency):
    return create_match(db,match)
    
@router.get('/{match_id}', status_code=status.HTTP_200_OK,response_model=MatchesBase)
def get_match_route(match_id: int, db: db_dependency):
    match = get_match(db, match_id)
    if not match:
        raise HTTPException(status_code=404, detail="Match not found")
    return match

@router.get('/get_matches/{team_id}', status_code=status.HTTP_200_OK)
def get_matches_route(team_id:int, db:db_dependency):
    home_matches = db.query(Matches).filter(Matches.HomeTeam == team_id).all()
    away_matches = db.query(Matches).filter(Matches.AwayTeam == team_id).all()
    return {"home_matches":home_matches,"away_matches":away_matches}

@router.get("/get_other_matches/{team_id}", status_code=status.HTTP_200_OK)
def get_other_matches_route(team_id:int, db:db_dependency):
    other_matches = db.query(Matches).filter(Matches.HomeTeam != team_id).filter(Matches.AwayTeam != team_id).all()
    return other_matches

@router.delete('/{match_id}', status_code=status.HTTP_200_OK)
def delete_match_route(match_id: int, db: db_dependency):
    return delete_matches(db, match_id)

