from fastapi import APIRouter, Request, Depends
from fastapi.templating import Jinja2Templates
from app.db.database import engine, SessionLocal
from sqlalchemy.orm import Session
from typing import Annotated
from app.models import Players,Teams,Saves,Matches,MatchEvents
from app.services import update_date
import pandas as pd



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
async def simulate_match(request: Request,db: db_dependency,match_id: int):
    startingxi = await request.json()
    match = db.query(Matches).filter(Matches.id == match_id).first()
    print(startingxi.keys())
    starting_players = startingxi['GK'] + startingxi['DEF'] + startingxi['MID'] + startingxi['ATT']
    print(starting_players)
    if len(starting_players) != 11:
        return {"error":"Not enough players in starting 11"}
    home_team = match.HomeTeam
    away_team = match.AwayTeam
    home_players = db.query(Players).filter(Players.team == home_team).all()
    away_players = db.query(Players).filter(Players.team == away_team).all()
    print(vars(home_players[0]))
    player_list = []
    for player in home_players:
        player_dict = vars(player)
        del player_dict['_sa_instance_state']
        player_dict['opp_code'] = away_team
        player_list.append(player_dict)
    for player in away_players:
        player_dict = vars(player)
        del player_dict['_sa_instance_state']
        player_dict['opp_code'] = home_team
        player_list.append(player_dict)

    starting_player_stats = []
    for i in player_list:
        if i['id'] in starting_players:
            i['starts'] = 1
            starting_player_stats.append(i)
        else:
            i['starts'] = 0
    
    user_team_df = pd.DataFrame(starting_player_stats)
    print(user_team_df.columns)
    opponent_code = user_team_df['opp_code'].unique()[0]
    opponent_df = pd.DataFrame([i for i in player_list if i['team'] == opponent_code])
    gks = opponent_df.loc[opponent_df['position'] == 'GK']
    defs = opponent_df.loc[opponent_df['position'].isin(['CB','RB','LB','RWB','LWB'])]
    mids = opponent_df.loc[opponent_df['position'].isin(['CM','CDM','CAM'])]
    atts = opponent_df.loc[opponent_df['position'].isin(['ST','CF','RW','LW','RM','LM','RF','LF'])]

    opponent_df.loc[opponent_df['id'] == gks.loc[gks['overall'].idxmax(),'id'],'starts'] = 1

    
 
    for i in range(4):
        opponent_df.loc[opponent_df['id'] == defs.loc[defs['overall'].idxmax(),'id'],'starts'] = 1
        defs = defs.drop(defs['overall'].idxmax())
    
    
    for i in range(3):
        opponent_df.loc[opponent_df['id'] == mids.loc[mids['overall'].idxmax(),'id'],'starts'] = 1
        mids = mids.drop(mids['overall'].idxmax())
    
   
    for i in range(3):
        opponent_df.loc[opponent_df['id'] == atts.loc[atts['overall'].idxmax(),'id'],'starts'] = 1
        atts = atts.drop(atts['overall'].idxmax())
    

    starting_opponent_df = opponent_df.loc[opponent_df['starts'] == 1].copy().reset_index(drop=True)


    print(starting_opponent_df)
    print(user_team_df)

    

