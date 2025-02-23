from fastapi import APIRouter, Request, Depends
from fastapi.templating import Jinja2Templates
from app.db.database import engine, SessionLocal
from sqlalchemy.orm import Session
from typing import Annotated
import tensorflow as tf 
from app.models import Matches,Players,MatchEvents
import pandas as pd
import numpy as np


model = tf.keras.models.load_model("predictor.keras")



def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


db_dependency = Annotated[Session, Depends(get_db)]

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")


@router.get("/simulatematch/{match_id}")
async def simulate_match(request: Request,db: db_dependency,match_id):
    match = db.query(Matches).filter(Matches.id == match_id).first()
    home_team = match.home_team
    away_team = match.away_team
    home_players = db.query(Players).filter(Players.team == home_team).all()
    away_players = db.query(Players).filter(Players.team == away_team).all()
    print(home_players)
    print(away_players)
    player_list = []
    for player in home_players:
        player_list.append(list(player.__dict__.values)[1:] + [away_team])
    for player in away_players:
        player_list.append(list(player.__dict__.values)[1:] + [home_team])

    return {"message": "Match simulated!"}
    





    

    

