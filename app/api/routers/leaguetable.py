from sqlalchemy.orm import Session
from app.models import Players, Teams, Matches, Saves, MatchEvents, LeagueTable,Transfers
from app.db.database import engine, SessionLocal
from fastapi import FastAPI, HTTPException, Depends, status, APIRouter, Request
from pydantic import BaseModel
from typing import Annotated
import app.models as models
from app.schemas import PlayersBase, TeamsBase, MatchesBase, SavesBase, MatchEventsBase, LeagueTableBase, TransfersBase
from app.services.leaguetable_service import *




router = APIRouter(prefix="/api/routers/leaguetable", tags=["leaguetable"])



def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


db_dependency = Annotated[Session, Depends(get_db)]

@router.post('/', status_code=status.HTTP_201_CREATED,response_model=LeagueTableBase)
def create_league_table_route(league_table: LeagueTableBase,db: db_dependency):
    return create_leaguetable(db,league_table)
    
@router.get('/{league_table_id}', status_code=status.HTTP_200_OK,response_model=LeagueTableBase)
def get_league_table_route(league_table_id: int, db: db_dependency):
    league_table = get_leaguetable(db, league_table_id)
    if not league_table:
        raise HTTPException(status_code=404, detail="League Table not found")
    return league_table

@router.delete('/{league_table_id}', status_code=status.HTTP_200_OK)
def delete_league_table_route(league_table_id: int, db: db_dependency):
    return delete_leaguetable(db, league_table_id)


@router.put("updaterow/{save_id}/{team_id}", status_code=status.HTTP_200_OK)
async def update_league_table(save_id: int,team_id: int,db: db_dependency,request:Request):
    stats = request.json()
    
    return update_league_table(db, save_id,team_id)

