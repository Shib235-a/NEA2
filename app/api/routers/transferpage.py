from fastapi import APIRouter, Request, Depends,Query
from fastapi.templating import Jinja2Templates
from app.models import LeagueTable,Transfers,Players,Teams,Saves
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

@router.get("/transferpage/{save_id}")
async def get_page(save_id: int,db:db_dependency, request: Request,name: str = Query(None),team: str = Query(None),nationality: str = Query(None),position:str = Query(None)):
    save = db.query(Saves).filter(Saves.id == save_id).first()
    if not save:
        return {"error": "Save not found"}
    user_team_id = save.Team
    transfers_made = db.query(Transfers).filter((Transfers.To == user_team_id)&(Transfers.Save == save_id)).all()
    available_players_query = db.query(Players).filter(Players.team != user_team_id)
    
    
    if name:
        available_players_query = available_players_query.filter(Players.name.ilike(f"%{name}%"))
    if team:
        team_id = db.query(Teams).filter(Teams.name.ilike(f"%{team}%")).first().id
        if team_id:
            available_players_query = available_players_query.filter(Players.team == team_id)
    if nationality:
        available_players_query = available_players_query.filter(Players.nationality.ilike(f"%{nationality}%"))
    if position:
        available_players_query = available_players_query.filter(Players.position.ilike(f"%{position}%"))

    available_players_all = available_players_query.all()
    available_players = []
    for player in available_players_all:
        player.team_name = db.query(Teams).filter(Teams.id == player.team).first().name
        if player.id in [transfer.Player for transfer in transfers_made]:
            print(f"removing {player.name}")
        else:
            available_players.append(player)
        
    
    for transfer in transfers_made:
        transfer.player_name = db.query(Players).filter(Players.id == transfer.Player).first().name
        transfer.from_team_name = db.query(Teams).filter(Teams.id == transfer.From).first().name
        transfer.to_team_name = db.query(Teams).filter(Teams.id == transfer.To).first().name


    return templates.TemplateResponse("transferpage.html", {"request": request, "save_id": save_id, "available_players":available_players,"transfers_made":transfers_made})

@router.post("/transferpage/maketransfer/{save_id}/{player_id}")
async def make_transfer(save_id: int,player_id: int,db:db_dependency):
    save = db.query(Saves).filter(Saves.id == save_id).first()
    if not save:
        return {"error": "Save not found"}
    user_team_id = save.Team
    player = db.query(Players).filter(Players.id == player_id).first()
    from_team_id = player.team
    transfer = Transfers(Player=player_id,From=from_team_id,To=user_team_id,Save=save_id)
    db.add(transfer)
    db.commit()
    db.refresh(transfer)
    return {"message": "Transfer made successfully."}
