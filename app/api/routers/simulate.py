from fastapi import APIRouter, Request, Depends
from fastapi.templating import Jinja2Templates
from app.db.database import engine, SessionLocal
from sqlalchemy.orm import Session
from typing import Annotated
from app.models import Players,Teams,Saves,Matches,MatchEvents
from app.services import update_date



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


@router.post("/simulate/simulatematch/{match_id}")
async def simulate_match(request: Request,db: db_dependency,match_id,startingxi):
    match = db.query(Matches).filter(Matches.id == match_id).first()
    home_team = match.HomeTeam
    away_team = match.AwayTeam
    home_players = db.query(Players).filter(Players.team == home_team).all()
    away_players = db.query(Players).filter(Players.team == away_team).all()
    print(startingxi)
    print(home_players[0].__dict__.items())
    player_list = []
    for player in home_players:
        player_list.append(list(player.__dict__.values())[1:] + [away_team])
    for player in away_players:
        player_list.append(list(player.__dict__.values())[1:] + [home_team])

    print(player_list)
    

