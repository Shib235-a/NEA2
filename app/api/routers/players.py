from sqlalchemy.orm import Session
from app.models import Players, Teams, Matches, Saves, MatchEvents, LeagueTable, Transfers
from app.db.database import engine, SessionLocal
from fastapi import FastAPI, HTTPException, Depends, status, APIRouter
from pydantic import BaseModel
from typing import Annotated
import app.models as models
from app.schemas import PlayersBase, TeamsBase, MatchesBase, SavesBase, MatchEventsBase, LeagueTableBase, TransfersBase
from app.services.player_service import *




router = APIRouter(prefix="/api/routers/players", tags=["players"])



def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


db_dependency = Annotated[Session, Depends(get_db)]


@router.post('/', status_code=status.HTTP_201_CREATED,response_model=PlayersBase)
def create_player_route(player: PlayersBase,db: db_dependency):
    return create_player(db,player)


    
@router.get('/{player_id}', status_code=status.HTTP_200_OK,response_model=PlayersBase)
def get_player_route(player_id: int, db: db_dependency):
    player = get_player(db, player_id)  # Calls the service function
    if not player:
        raise HTTPException(status_code=404, detail="Player not found")
    return player

@router.delete('/player_id}', status_code=status.HTTP_200_OK)
def delete_player_route(player_id: int, db: db_dependency):
    return delete_player(db, player_id)






