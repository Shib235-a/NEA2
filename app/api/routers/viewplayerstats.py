from fastapi import APIRouter, Request, Depends
from fastapi.templating import Jinja2Templates
from app.models import LeagueTable,MatchEvents,Saves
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



@router.get("/viewplayerstats/{save_id}")
async def get_page(save_id: int,db:db_dependency, request: Request):
    return templates.TemplateResponse("viewplayerstats.html", {"request": request, "save_id": save_id})


@router.get("/getplayerstats/{save_id}")
async def get_table(save_id: int,db:db_dependency,request:Request):
    save = db.query(Saves).filter(Saves.id == save_id).first()
    if not save:
        return {"error": "Save not found"}
    matchevents = db.query(MatchEvents).filter(MatchEvents.Save == save_id).all()
    player_goals_dict = {}
    player_assists_dict = {}

    for event in matchevents:
        if event.Event == "Goal":
            if event.Player in player_goals_dict:
                player_goals_dict[event.Player] += 1
            else:
                player_goals_dict[event.Player] = 1
        if event.Event == "Assist":
            if event.Player in player_assists_dict:
                player_assists_dict[event.Player] += 1
            else:
                player_assists_dict[event.Player] = 1

    player_goals = [{"player": player, "goals": goals} for player, goals in player_goals_dict.items()]
    player_assists = [{"player": player, "assists": assists} for player, assists in player_assists_dict.items()]

    player_goals = sorted(player_goals, key=lambda x: x["goals"], reverse=True)
    player_assists = sorted(player_assists, key=lambda x: x["assists"], reverse=True)
    
    return {"player_goals": player_goals, "player_assists": player_assists}
