from fastapi import APIRouter, Request, Depends
from fastapi.templating import Jinja2Templates
from app.db.database import engine, SessionLocal
from sqlalchemy.orm import Session
from typing import Annotated
from app.models import Players,Teams,Saves,Transfers
from fastapi.responses import JSONResponse



def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


db_dependency = Annotated[Session, Depends(get_db)]


router = APIRouter()
templates = Jinja2Templates(directory="app/templates")



starting_XI = {"GK":[],"DEF":[],"MID":[],"ATT":[]}

def get_position_group(position):
    if position.upper() == "GK":
        return "GK"
    elif position.upper() in ["RB","LB","CB","RWB","LWB"]:
        return "DEF"
    elif position.upper() in ["CDM","CM","CAM"]:
        return "MID"
    elif position.upper() in ["RW","LW","ST","CF","RM","LM","RF","LF"]:
        return "ATT"


formation = {"GK":1,"DEF":4,"MID":3,"ATT":3}


@router.get("/teammanagement/{save_id}")
async def manage_team_page(save_id: int, request: Request,db: db_dependency):
    save = db.query(Saves).filter(Saves.id == save_id).first()
    if not save:
        return JSONResponse(content={"error": "Save not found"}, status_code=404)
    team = db.query(Teams).filter(Teams.id == save.Team).first()
    transfers = db.query(Transfers).filter(Transfers.Save == save_id).all()
    players = db.query(Players).filter(Players.team == team.id).all()
    for transfer in transfers:
        player = db.query(Players).filter(Players.id == transfer.Player).first()
        players.append(player)
    return templates.TemplateResponse("manageteam.html", {"request": request, "players": players,"Starting_XI":starting_XI})


@router.post("/teammanagement/addtostartingxi/{player_id}")
async def add_to_startingxi(player_id:int, request:Request,db:db_dependency):
    player = db.query(Players).filter(Players.id == player_id).first()
    if not player:
        return {"error":"Player not found"}
    if len(starting_XI[get_position_group(player.position)]) >= formation[get_position_group(player.position)]:
        return {"error":"Too many players in this position"}
    else:
        starting_XI[get_position_group(player.position)].append(player_id)
        return {"success":"Player added to starting XI"}
    
@router.post("/teammanagement/removefromstartingxi/{player_id}")
async def remove_from_startingxi(player_id:int, request:Request, db:db_dependency):
    player = db.query(Players).filter(Players.id == player_id).first()
    if not player:
        return {"error":"Player not found"}
    if player_id in starting_XI[get_position_group(player.position)]:
        starting_XI[get_position_group(player.position)].remove(player_id)
        return {"success":"Player removed from starting XI"}
    else:
        return {"error":"Player not in starting XI"}
    

@router.get("/teammanagement/startingxi/getstartingxi")
async def get_starting_xi(request:Request):
    return JSONResponse(content={"starting_XI": starting_XI}, status_code=200)


@router.post("/teammanagement/startingxi/reset")
async def reset_starting_xi(request:Request):
    global starting_XI
    starting_XI = {"GK":[],"DEF":[],"MID":[],"ATT":[]}
    return {"success":"Starting XI reset"}


    
    