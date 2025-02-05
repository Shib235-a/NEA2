from sqlalchemy.orm import Session
from app.models import Players, Teams, Matches, Saves, MatchEvents, LeagueTable,Transfers
from app.db.database import engine, SessionLocal
from fastapi import FastAPI, HTTPException, Depends, status, APIRouter
from pydantic import BaseModel
from typing import Annotated
import app.models as models
from app.schemas import PlayersBase, TeamsBase, MatchesBase, SavesBase, MatchEventsBase, LeagueTableBase, TransfersBase
from app.services.transfers_service import *



router = APIRouter(prefix="/transfers", tags=["transfers"])



def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


db_dependency = Annotated[Session, Depends(get_db)]

@router.post('/', status_code=status.HTTP_201_CREATED,response_model=TransfersBase)
def create_transfers_route(transfer: TransfersBase,db: db_dependency):
    return create_transfer(db,transfer)
    
@router.get('/{transfer_id}', status_code=status.HTTP_200_OK,response_model=TransfersBase)
def get_transfer_route(transfer_id: int, db: db_dependency):
    transfer = get_transfers(db, transfer_id)
    if not transfer:
        raise HTTPException(status_code=404, detail="Transfer not found")
    return transfer

@router.delete('/{transfer_id}', status_code=status.HTTP_200_OK)
def delete_transfer_route(transfer_id: int, db: db_dependency):
    return delete_transfers(db, transfer_id)
