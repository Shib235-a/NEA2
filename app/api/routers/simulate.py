from fastapi import APIRouter, Request, Depends
from fastapi.templating import Jinja2Templates
from app.db.database import engine, SessionLocal
from sqlalchemy.orm import Session
from typing import Annotated
from app.models import Players,Teams,Saves,Matches,MatchEvents,LeagueTable,Transfers
from app.services import update_date
import pandas as pd
import tensorflow as tf
import numpy as np
from sklearn.preprocessing import StandardScaler
import copy

model  = tf.keras.models.load_model("predictor.keras")

def get_numerical_match_inputs(match_df):
    df = match_df.copy(deep=True)
    scaler = StandardScaler()
    home_ovr_norm = np.array(df['home_overall']/99.0)
    away_ovr_norm = np.array(df['away_overall']/99.0)
    home_form_norm = scaler.fit_transform(np.array(df['home_rolling_goals']).reshape(-1,1))
    away_form_norm = scaler.fit_transform(np.array(df['away_rolling_goals']).reshape(-1,1))
    num_features = np.column_stack((home_ovr_norm,away_ovr_norm,home_form_norm,away_form_norm))
    return num_features


def get_numerical_player_inputs(player_df):
    df = player_df.copy(deep=True)
    scaler = StandardScaler()
    stats_norm = df[['overall','pace','shooting','passing','dribbling','defending','physical']]/99.0
    goals_norm = scaler.fit_transform(np.array(df['rolling_goals']).reshape(-1,1))
    assists_norm = scaler.fit_transform(np.array(df['rolling_assists']).reshape(-1,1))
    red_cards_norm = scaler.fit_transform(np.array(df['rolling_red_cards']).reshape(-1,1))
    numerical_features = np.column_stack((stats_norm,goals_norm,assists_norm,red_cards_norm))
    return numerical_features

result_dict = {
    0: "Home Win",
    1: "Draw",
    2: "Away Win"
}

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


@router.post("/simulate/simulatematch/{save_id}/{match_id}")
async def simulate_match(request: Request,db: db_dependency,match_id: int,save_id: int):
    startingxi = await request.json()
    match = db.query(Matches).filter(Matches.id == match_id).first()
    transfers = db.query(Transfers).filter(Transfers.Save == save_id).all()

    starting_players = startingxi['GK'] + startingxi['DEF'] + startingxi['MID'] + startingxi['ATT']

    if len(starting_players) != 11:
        return {"error":"Not enough players in starting 11"}
    home_team = match.HomeTeam
    away_team = match.AwayTeam


        

    home_players = db.query(Players).filter(Players.team == home_team).all()
    away_players = db.query(Players).filter(Players.team == away_team).all()

    for transfer in transfers:
        if transfer.To == home_team:
            player = db.query(Players).filter(Players.id == transfer.Player).first()
            if player:
                player_copy = copy.deepcopy(player)
                player_copy.team = home_team
                home_players.append(player_copy)
        if transfer.To == away_team:
            player = db.query(Players).filter(Players.id == transfer.Player).first()
            if player:
                player_copy = copy.deepcopy(player)
                player_copy.team = away_team
                away_players.append(player_copy)
        if transfer.From == home_team:
            home_players = [i for i in home_players if i.id != transfer.Player]
        if transfer.From == away_team:
            away_players = [i for i in away_players if i.id != transfer.Player]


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
    
    opponent_code = user_team_df['opp_code'].unique()[0]
    user_code = user_team_df['team'].unique()[0]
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

    home_events = db.query(MatchEvents).filter((MatchEvents.Team == home_team) & (MatchEvents.Save == save_id)).distinct(MatchEvents.Match).order_by(MatchEvents.Match.desc()).limit(5).all()
    away_events = db.query(MatchEvents).filter((MatchEvents.Team == away_team) & (MatchEvents.Save == save_id)).distinct(MatchEvents.Match).order_by(MatchEvents.Match.desc()).limit(5).all()

    home_form = 0
    away_form = 0
    home_game_count = pd.Series([i.Match for i in home_events]).unique().shape[0]
    away_game_count = pd.Series([i.Match for i in away_events]).unique().shape[0]

    try:
        for event in home_events:
            if event.Event == "Goal":
                home_form += 1
    except:
        pass

    try:
        for event in away_events:
            if event.Event == "Goal":
                away_form += 1
    except:
        pass

    is_home = home_team == user_code

    if is_home:
        home_overall = user_team_df['overall'].mean()
        away_overall = starting_opponent_df['overall'].mean()
    else:
        home_overall = starting_opponent_df['overall'].mean()
        away_overall = user_team_df['overall'].mean()


    try:
        home_form = home_form/home_game_count
        away_form = away_form/away_game_count
    except:
        pass

    merged_player_df = pd.concat([user_team_df,starting_opponent_df],axis=0).reset_index(drop=True)

    merged_player_df['home_code'] = [home_team for i in range(22)]
    merged_player_df['away_code'] = [away_team for i in range(22)]
    merged_player_df['home_overall'] = [home_overall for i in range(22)]
    merged_player_df['away_overall'] = [away_overall for i in range(22)]
    merged_player_df['home_rolling_goals'] = [home_form for i in range(22)]
    merged_player_df['away_rolling_goals'] = [away_form for i in range(22)]

    for player_id in merged_player_df['id']:
        player_events = db.query(MatchEvents).filter((MatchEvents.Player == player_id) & (MatchEvents.Save == save_id)).distinct(MatchEvents.Match).order_by(MatchEvents.Match.desc()).limit(5).all()
        goals = 0
        assists = 0
        red_cards = 0
        try:
            for event in player_events:
                if event.Event == "Goal":
                    goals += 1
                if event.Event == "Assist":
                    assists += 1
                if event.Event == "Red Card":
                    red_cards += 1
        except:
            pass

        game_count = pd.Series([i.Match for i in player_events]).unique().shape[0]
        try:
            goals = goals/game_count
            assists = assists/game_count
            red_cards = red_cards/game_count
        except:
            pass

        merged_player_df.loc[merged_player_df['id'] == player_id,'rolling_goals'] = goals
        merged_player_df.loc[merged_player_df['id'] == player_id,'rolling_assists'] = assists
        merged_player_df.loc[merged_player_df['id'] == player_id,'rolling_red_cards'] = red_cards


    match_features = get_numerical_match_inputs(merged_player_df)
    player_features = get_numerical_player_inputs(merged_player_df)

    predictions = model.predict([
        merged_player_df['home_code'].values,
        merged_player_df['away_code'].values,
        match_features,
        merged_player_df['team'].values,
        merged_player_df['opp_code'].values,
        player_features,
        merged_player_df['starts'].values
    ])

    result_probs = predictions[0]
    result_list = []

    for prob in result_probs:
        result_list.append(np.argmax(prob))

    match_result = max(set(result_list),key=result_list.count)

    home_goal_arr = predictions[1]
    home_goal_arr = np.round(home_goal_arr)
    home_goal_list = []
    for i in home_goal_arr:
        home_goal_list.append(i[0])


    home_goals = int(max(set(home_goal_list),key=home_goal_list.count))

    away_goal_arr = predictions[2]
    away_goal_arr = np.round(away_goal_arr)
    away_goal_list = []
    for i in away_goal_arr:
        away_goal_list.append(i[0])


    away_goals = int(max(set(away_goal_list),key=away_goal_list.count))

    home_goals = home_goals//2
    away_goals = away_goals//2

    merged_player_df['goals_pred'] = predictions[3]
    home_scorers = merged_player_df.loc[merged_player_df['team']==home_team,["name","goals_pred"]].sort_values(by="goals_pred",ascending=False).iloc[:home_goals,:]
    away_scorers = merged_player_df.loc[merged_player_df['team']==away_team,["name","goals_pred"]].sort_values(by="goals_pred",ascending=False).iloc[:away_goals,:]

    merged_player_df['assists_pred'] = predictions[4]
    home_assisters = merged_player_df.loc[merged_player_df['team']==home_team,["name","assists_pred"]].sort_values(by="assists_pred",ascending=False).iloc[:home_goals,:]
    away_assisters = merged_player_df.loc[merged_player_df['team']==away_team,["name","assists_pred"]].sort_values(by="assists_pred",ascending=False).iloc[:away_goals,:]

    for player in home_scorers['name']:
        if merged_player_df.loc[merged_player_df['name'] == player,'position'].values[0] == "GK":
            home_scorers = home_scorers.drop(home_scorers[home_scorers['name'] == player].index)
            home_scorers = home_scorers._append(merged_player_df.loc[merged_player_df['team']==home_team,["name","goals_pred"]].sort_values(by="goals_pred",ascending=False).iloc[home_goals:home_goals+1,:])

    for player in away_scorers['name']:
        if merged_player_df.loc[merged_player_df['name'] == player,'position'].values[0] == "GK":
            away_scorers = away_scorers.drop(away_scorers[away_scorers['name'] == player].index)
            away_scorers = away_scorers._append(merged_player_df.loc[merged_player_df['team']==away_team,["name","goals_pred"]].sort_values(by="goals_pred",ascending=False).iloc[away_goals:away_goals+1,:])
    
    for player in home_assisters['name']:
        if merged_player_df.loc[merged_player_df['name'] == player,'position'].values[0] == "GK":
            home_assisters = home_assisters.drop(home_assisters[home_assisters['name'] == player].index)
            home_assisters = home_assisters._append(merged_player_df.loc[merged_player_df['team']==home_team,["name","assists_pred"]].sort_values(by="assists_pred",ascending=False).iloc[home_goals:home_goals+1,:])
    

    for player in away_assisters['name']:
        if merged_player_df.loc[merged_player_df['name'] == player,'position'].values[0] == "GK":
            away_assisters = away_assisters.drop(away_assisters[away_assisters['name'] == player].index)
            away_assisters = away_assisters._append(merged_player_df.loc[merged_player_df['team']==away_team,["name","assists_pred"]].sort_values(by="assists_pred",ascending=False).iloc[away_goals:away_goals+1,:])

    if home_goals == 1:
        if home_scorers['name'].values[0] == home_assisters['name'].values[0]:
            home_assisters = merged_player_df.loc[merged_player_df['team']==home_team,["name","assists_pred"]].sort_values(by="assists_pred",ascending=False).iloc[home_goals:home_goals+1,:]
            if merged_player_df.loc[merged_player_df['name'] == home_assisters['name'].values[0],'position'].values[0] == "GK":
                home_assisters = merged_player_df.loc[merged_player_df['team']==away_team,["name","assists_pred"]].sort_values(by="assists_pred",ascending=False).iloc[home_goals+1:home_goals+2,:]
    
    if away_goals == 1:
        if away_scorers['name'].values[0] == away_assisters['name'].values[0]:
            away_assisters = merged_player_df.loc[merged_player_df['team']==away_team,["name","assists_pred"]].sort_values(by="assists_pred",ascending=False).iloc[away_goals:away_goals+1,:]
            if merged_player_df.loc[merged_player_df['name'] == away_assisters['name'].values[0],'position'].values[0] == "GK":
                away_assisters = merged_player_df.loc[merged_player_df['team']==away_team,["name","assists_pred"]].sort_values(by="assists_pred",ascending=False).iloc[away_goals+1:away_goals+2,:]



    for i in home_scorers['name']:
        db.add(MatchEvents(Match=match_id,Player=int(merged_player_df.loc[merged_player_df['name'] == i,'id'].values[0]),Team=home_team,Event="Goal",Save=save_id))
    for i in away_scorers['name']:
        db.add(MatchEvents(Match=match_id,Player=int(merged_player_df.loc[merged_player_df['name'] == i,'id'].values[0]),Team=away_team,Event="Goal",Save=save_id))
    for i in home_assisters['name']:
        db.add(MatchEvents(Match=match_id,Player=int(merged_player_df.loc[merged_player_df['name'] == i,'id'].values[0]),Team=home_team,Event="Assist",Save=save_id))
    for i in away_assisters['name']:
        db.add(MatchEvents(Match=match_id,Player=int(merged_player_df.loc[merged_player_df['name'] == i,'id'].values[0]),Team=away_team,Event="Assist",Save=save_id))
    
    

    if home_goals > away_goals:
        db.query(LeagueTable).filter(LeagueTable.Save == save_id, LeagueTable.Team == home_team).update({
            LeagueTable.Wins: LeagueTable.Wins + 1,
            LeagueTable.Points: LeagueTable.Points + 3,
            LeagueTable.GoalsFor: LeagueTable.GoalsFor + home_goals,
            LeagueTable.GoalsAgainst: LeagueTable.GoalsAgainst + away_goals,
            LeagueTable.GoalDifference: LeagueTable.GoalDifference + (home_goals - away_goals),
            LeagueTable.Played: LeagueTable.Played + 1
        }, synchronize_session=False)

        db.query(LeagueTable).filter(LeagueTable.Save == save_id, LeagueTable.Team == away_team).update({
            LeagueTable.Losses: LeagueTable.Losses + 1,
            LeagueTable.GoalsFor: LeagueTable.GoalsFor + away_goals,
            LeagueTable.GoalsAgainst: LeagueTable.GoalsAgainst + home_goals,
            LeagueTable.GoalDifference: LeagueTable.GoalDifference + (away_goals - home_goals),
            LeagueTable.Played: LeagueTable.Played + 1
        }, synchronize_session=False)

    elif away_goals > home_goals:
        db.query(LeagueTable).filter(LeagueTable.Save == save_id, LeagueTable.Team == home_team).update({
            LeagueTable.Losses: LeagueTable.Losses + 1,
            LeagueTable.GoalsFor: LeagueTable.GoalsFor + home_goals,
            LeagueTable.GoalsAgainst: LeagueTable.GoalsAgainst + away_goals,
            LeagueTable.GoalDifference: LeagueTable.GoalDifference + (home_goals - away_goals),
            LeagueTable.Played: LeagueTable.Played + 1
        }, synchronize_session=False)

        db.query(LeagueTable).filter(LeagueTable.Save == save_id, LeagueTable.Team == away_team).update({
            LeagueTable.Wins: LeagueTable.Wins + 1,
            LeagueTable.Points: LeagueTable.Points + 3,
            LeagueTable.GoalsFor: LeagueTable.GoalsFor + away_goals,
            LeagueTable.GoalsAgainst: LeagueTable.GoalsAgainst + home_goals,
            LeagueTable.GoalDifference: LeagueTable.GoalDifference + (away_goals - home_goals),
            LeagueTable.Played: LeagueTable.Played + 1
        }, synchronize_session=False)

    else:  # Draw
        db.query(LeagueTable).filter(LeagueTable.Save == save_id, LeagueTable.Team == home_team).update({
            LeagueTable.Draws: LeagueTable.Draws + 1,
            LeagueTable.Points: LeagueTable.Points + 1,
            LeagueTable.GoalsFor: LeagueTable.GoalsFor + home_goals,
            LeagueTable.GoalsAgainst: LeagueTable.GoalsAgainst + away_goals,
            LeagueTable.Played: LeagueTable.Played + 1
        }, synchronize_session=False)

        db.query(LeagueTable).filter(LeagueTable.Save == save_id, LeagueTable.Team == away_team).update({
            LeagueTable.Draws: LeagueTable.Draws + 1,
            LeagueTable.Points: LeagueTable.Points + 1,
            LeagueTable.GoalsFor: LeagueTable.GoalsFor + away_goals,
            LeagueTable.GoalsAgainst: LeagueTable.GoalsAgainst + home_goals,
            LeagueTable.Played: LeagueTable.Played + 1
        }, synchronize_session=False)

    db.commit()

    print(merged_player_df)

    return {"result":result_dict[match_result],"home_goals":home_goals,"away_goals":away_goals,"home_scorers":home_scorers.to_dict(orient="records"),"away_scorers":away_scorers.to_dict(orient="records"),"home_assisters":home_assisters.to_dict(orient="records"),"away_assisters":away_assisters.to_dict(orient="records")}


@router.post("/simulate/simulateothermatch/{save_id}/{match_id}")
async def simulate_other_match(request:Request,db: db_dependency,match_id: int,save_id: int):
    match = db.query(Matches).filter(Matches.id == match_id).first()
    transfers = db.query(Transfers).filter(Transfers.Save == save_id).all()
    home_team = match.HomeTeam
    away_team = match.AwayTeam

    home_players = db.query(Players).filter(Players.team == home_team).all()
    away_players = db.query(Players).filter(Players.team == away_team).all()

    for transfer in transfers:
        if transfer.To == home_team:
            player = db.query(Players).filter(Players.id == transfer.Player).first()
            if player:
                player_copy = copy.deepcopy(player)
                player_copy.team = home_team
                home_players.append(player_copy)
        if transfer.To == away_team:
            player = db.query(Players).filter(Players.id == transfer.Player).first()
            if player:
                player_copy = copy.deepcopy(player)
                player_copy.team = away_team
                away_players.append(player_copy)
        if transfer.From == home_team:
            home_players = [i for i in home_players if i.id != transfer.Player]
        if transfer.From == away_team:
            away_players = [i for i in away_players if i.id != transfer.Player]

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

    home_df = pd.DataFrame([i for i in player_list if i['team'] == home_team])
    away_df = pd.DataFrame([i for i in player_list if i['team'] == away_team])

    home_overall = home_df['overall'].mean()
    away_overall = away_df['overall'].mean()

    home_form = 0
    away_form = 0

    home_events = db.query(MatchEvents).filter((MatchEvents.Team == home_team) & (MatchEvents.Save == save_id)).distinct(MatchEvents.Match).order_by(MatchEvents.Match.desc()).limit(5).all()
    away_events = db.query(MatchEvents).filter((MatchEvents.Team == away_team) & (MatchEvents.Save == save_id)).distinct(MatchEvents.Match).order_by(MatchEvents.Match.desc()).limit(5).all()

    home_game_count = pd.Series([i.Match for i in home_events]).unique().shape[0]
    away_game_count = pd.Series([i.Match for i in away_events]).unique().shape[0]

    try:
        for event in home_events:
            if event.Event == "Goal":
                home_form += 1
    except:
        pass

    try:
        for event in away_events:
            if event.Event == "Goal":
                away_form += 1
    except:
        pass

    try:
        home_form = home_form/home_game_count
        away_form = away_form/away_game_count
    except:
        pass

    
    home_gks = home_df.loc[home_df['position'] == 'GK']
    home_defs = home_df.loc[home_df['position'].isin(['CB','RB','LB','RWB','LWB'])]
    home_mids = home_df.loc[home_df['position'].isin(['CM','CDM','CAM'])]
    home_atts = home_df.loc[home_df['position'].isin(['ST','CF','RW','LW','RM','LM','RF','LF'])]

    home_df.loc[home_df['id'] == home_gks.loc[home_gks['overall'].idxmax(),'id'],'starts'] = 1

 
    for i in range(4):
        home_df.loc[home_df['id'] == home_defs.loc[home_defs['overall'].idxmax(),'id'],'starts'] = 1
        home_defs = home_defs.drop(home_defs['overall'].idxmax())
    
    
    for i in range(3):
        home_df.loc[home_df['id'] == home_mids.loc[home_mids['overall'].idxmax(),'id'],'starts'] = 1
        home_mids = home_mids.drop(home_mids['overall'].idxmax())
    
   
    for i in range(3):
        home_df.loc[home_df['id'] == home_atts.loc[home_atts['overall'].idxmax(),'id'],'starts'] = 1
        home_atts = home_atts.drop(home_atts['overall'].idxmax())

    
    away_gks = away_df.loc[away_df['position'] == 'GK']
    away_defs = away_df.loc[away_df['position'].isin(['CB','RB','LB','RWB','LWB'])]
    away_mids = away_df.loc[away_df['position'].isin(['CM','CDM','CAM'])]
    away_atts = away_df.loc[away_df['position'].isin(['ST','CF','RW','LW','RM','LM','RF','LF'])]

    away_df.loc[away_df['id'] == away_gks.loc[away_gks['overall'].idxmax(),'id'],'starts'] = 1
    
    for i in range(4):
        away_df.loc[away_df['id'] == away_defs.loc[away_defs['overall'].idxmax(),'id'],'starts'] = 1
        away_defs = away_defs.drop(away_defs['overall'].idxmax())
    
    for i in range(3):
        away_df.loc[away_df['id'] == away_mids.loc[away_mids['overall'].idxmax(),'id'],'starts'] = 1
        away_mids = away_mids.drop(away_mids['overall'].idxmax())
    
    for i in range(3):
        away_df.loc[away_df['id'] == away_atts.loc[away_atts['overall'].idxmax(),'id'],'starts'] = 1
        away_atts = away_atts.drop(away_atts['overall'].idxmax())
    
    home_df_starting = home_df.loc[home_df['starts'] == 1].copy().reset_index(drop=True)
    away_df_starting = away_df.loc[away_df['starts'] == 1].copy().reset_index(drop=True)

    merged_player_df = pd.concat([home_df_starting,away_df_starting],axis=0).reset_index(drop=True)

    merged_player_df['home_code'] = [home_team for i in range(22)]
    merged_player_df['away_code'] = [away_team for i in range(22)]
    merged_player_df['home_overall'] = [home_overall for i in range(22)]
    merged_player_df['away_overall'] = [away_overall for i in range(22)]
    merged_player_df['home_rolling_goals'] = [home_form for i in range(22)]
    merged_player_df['away_rolling_goals'] = [away_form for i in range(22)]

    for player_id in merged_player_df['id']:
        player_events = db.query(MatchEvents).filter((MatchEvents.Player == player_id) & (MatchEvents.Save == save_id)).distinct(MatchEvents.Match).order_by(MatchEvents.Match.desc()).limit(5).all()
        goals = 0
        assists = 0
        red_cards = 0
        try:
            for event in player_events:
                if event.Event == "Goal":
                    goals += 1
                if event.Event == "Assist":
                    assists += 1
                if event.Event == "Red Card":
                    red_cards += 1
        except:
            pass

        game_count = pd.Series([i.Match for i in player_events]).unique().shape[0]
        try:
            goals = goals/game_count
            assists = assists/game_count
            red_cards = red_cards/game_count
        except:
            pass

        merged_player_df.loc[merged_player_df['id'] == player_id,'rolling_goals'] = goals
        merged_player_df.loc[merged_player_df['id'] == player_id,'rolling_assists'] = assists
        merged_player_df.loc[merged_player_df['id'] == player_id,'rolling_red_cards'] = red_cards
    
    match_features = get_numerical_match_inputs(merged_player_df)
    player_features = get_numerical_player_inputs(merged_player_df)

    predictions = model.predict([
        merged_player_df['home_code'].values,
        merged_player_df['away_code'].values,
        match_features,
        merged_player_df['team'].values,
        merged_player_df['opp_code'].values,
        player_features,
        merged_player_df['starts'].values
    ])

    result_probs = predictions[0]
    result_list = []

    for prob in result_probs:
        result_list.append(np.argmax(prob))

    match_result = max(set(result_list),key=result_list.count)

    home_goal_arr = predictions[1]
    home_goal_arr = np.round(home_goal_arr)
    home_goal_list = []
    for i in home_goal_arr:
        home_goal_list.append(i[0])
    
    home_goals = int(max(set(home_goal_list),key=home_goal_list.count))

    away_goal_arr = predictions[2]
    away_goal_arr = np.round(away_goal_arr)
    away_goal_list = []
    for i in away_goal_arr:
        away_goal_list.append(i[0])
    
    away_goals = int(max(set(away_goal_list),key=away_goal_list.count))

    home_goals = home_goals//2
    away_goals = away_goals//2

    merged_player_df['goals_pred'] = predictions[3]
    home_scorers = merged_player_df.loc[merged_player_df['team']==home_team,["name","goals_pred"]].sort_values(by="goals_pred",ascending=False).iloc[:home_goals,:]
    away_scorers = merged_player_df.loc[merged_player_df['team']==away_team,["name","goals_pred"]].sort_values(by="goals_pred",ascending=False).iloc[:away_goals,:]

    merged_player_df['assists_pred'] = predictions[4]
    home_assisters = merged_player_df.loc[merged_player_df['team']==home_team,["name","assists_pred"]].sort_values(by="assists_pred",ascending=False).iloc[:home_goals,:]
    away_assisters = merged_player_df.loc[merged_player_df['team']==away_team,["name","assists_pred"]].sort_values(by="assists_pred",ascending=False).iloc[:away_goals,:]

    for player in home_scorers['name']:
        if merged_player_df.loc[merged_player_df['name'] == player,'position'].values[0] == "GK":
            home_scorers = home_scorers.drop(home_scorers[home_scorers['name'] == player].index)
            home_scorers = home_scorers._append(merged_player_df.loc[merged_player_df['team']==home_team,["name","goals_pred"]].sort_values(by="goals_pred",ascending=False).iloc[home_goals:home_goals+1,:])

    for player in away_scorers['name']:
        if merged_player_df.loc[merged_player_df['name'] == player,'position'].values[0] == "GK":
            away_scorers = away_scorers.drop(away_scorers[away_scorers['name'] == player].index)
            away_scorers = away_scorers._append(merged_player_df.loc[merged_player_df['team']==away_team,["name","goals_pred"]].sort_values(by="goals_pred",ascending=False).iloc[away_goals:away_goals+1,:])
    
    for player in home_assisters['name']:
        if merged_player_df.loc[merged_player_df['name'] == player,'position'].values[0] == "GK":
            home_assisters = home_assisters.drop(home_assisters[home_assisters['name'] == player].index)
            home_assisters = home_assisters._append(merged_player_df.loc[merged_player_df['team']==home_team,["name","assists_pred"]].sort_values(by="assists_pred",ascending=False).iloc[home_goals:home_goals+1,:])
    

    for player in away_assisters['name']:
        if merged_player_df.loc[merged_player_df['name'] == player,'position'].values[0] == "GK":
            away_assisters = away_assisters.drop(away_assisters[away_assisters['name'] == player].index)
            away_assisters = away_assisters._append(merged_player_df.loc[merged_player_df['team']==away_team,["name","assists_pred"]].sort_values(by="assists_pred",ascending=False).iloc[away_goals:away_goals+1,:])

    if home_goals == 1:
        if home_scorers['name'].values[0] == home_assisters['name'].values[0]:
            home_assisters = merged_player_df.loc[merged_player_df['team']==home_team,["name","assists_pred"]].sort_values(by="assists_pred",ascending=False).iloc[home_goals:home_goals+1,:]
            if merged_player_df.loc[merged_player_df['name'] == home_assisters['name'].values[0],'position'].values[0] == "GK":
                home_assisters = merged_player_df.loc[merged_player_df['team']==away_team,["name","assists_pred"]].sort_values(by="assists_pred",ascending=False).iloc[home_goals+1:home_goals+2,:]
    
    if away_goals == 1:
        if away_scorers['name'].values[0] == away_assisters['name'].values[0]:
            away_assisters = merged_player_df.loc[merged_player_df['team']==away_team,["name","assists_pred"]].sort_values(by="assists_pred",ascending=False).iloc[away_goals:away_goals+1,:]
            if merged_player_df.loc[merged_player_df['name'] == away_assisters['name'].values[0],'position'].values[0] == "GK":
                away_assisters = merged_player_df.loc[merged_player_df['team']==away_team,["name","assists_pred"]].sort_values(by="assists_pred",ascending=False).iloc[away_goals+1:away_goals+2,:]

    for i in home_scorers['name']:
        db.add(MatchEvents(Match=match_id,Player=int(merged_player_df.loc[merged_player_df['name'] == i,'id'].values[0]),Team=home_team,Event="Goal",Save=save_id))
    for i in away_scorers['name']:
        db.add(MatchEvents(Match=match_id,Player=int(merged_player_df.loc[merged_player_df['name'] == i,'id'].values[0]),Team=away_team,Event="Goal",Save=save_id))
    for i in home_assisters['name']:
        db.add(MatchEvents(Match=match_id,Player=int(merged_player_df.loc[merged_player_df['name'] == i,'id'].values[0]),Team=home_team,Event="Assist",Save=save_id))
    for i in away_assisters['name']:
        db.add(MatchEvents(Match=match_id,Player=int(merged_player_df.loc[merged_player_df['name'] == i,'id'].values[0]),Team=away_team,Event="Assist",Save=save_id))
    

    if home_goals > away_goals:
        db.query(LeagueTable).filter(LeagueTable.Save == save_id, LeagueTable.Team == home_team).update({
            LeagueTable.Wins: LeagueTable.Wins + 1,
            LeagueTable.Points: LeagueTable.Points + 3,
            LeagueTable.GoalsFor: LeagueTable.GoalsFor + home_goals,
            LeagueTable.GoalsAgainst: LeagueTable.GoalsAgainst + away_goals,
            LeagueTable.GoalDifference: LeagueTable.GoalDifference + (home_goals - away_goals),
            LeagueTable.Played: LeagueTable.Played + 1
        }, synchronize_session=False)

        db.query(LeagueTable).filter(LeagueTable.Save == save_id, LeagueTable.Team == away_team).update({
            LeagueTable.Losses: LeagueTable.Losses + 1,
            LeagueTable.GoalsFor: LeagueTable.GoalsFor + away_goals,
            LeagueTable.GoalsAgainst: LeagueTable.GoalsAgainst + home_goals,
            LeagueTable.GoalDifference: LeagueTable.GoalDifference + (away_goals - home_goals),
            LeagueTable.Played: LeagueTable.Played + 1
        }, synchronize_session=False)

    elif away_goals > home_goals:
        db.query(LeagueTable).filter(LeagueTable.Save == save_id, LeagueTable.Team == home_team).update({
            LeagueTable.Losses: LeagueTable.Losses + 1,
            LeagueTable.GoalsFor: LeagueTable.GoalsFor + home_goals,
            LeagueTable.GoalsAgainst: LeagueTable.GoalsAgainst + away_goals,
            LeagueTable.GoalDifference: LeagueTable.GoalDifference + (home_goals - away_goals),
            LeagueTable.Played: LeagueTable.Played + 1
        }, synchronize_session=False)

        db.query(LeagueTable).filter(LeagueTable.Save == save_id, LeagueTable.Team == away_team).update({
            LeagueTable.Wins: LeagueTable.Wins + 1,
            LeagueTable.Points: LeagueTable.Points + 3,
            LeagueTable.GoalsFor: LeagueTable.GoalsFor + away_goals,
            LeagueTable.GoalsAgainst: LeagueTable.GoalsAgainst + home_goals,
            LeagueTable.GoalDifference: LeagueTable.GoalDifference + (away_goals - home_goals),
            LeagueTable.Played: LeagueTable.Played + 1
        }, synchronize_session=False)

    else:  # Draw
        db.query(LeagueTable).filter(LeagueTable.Save == save_id, LeagueTable.Team == home_team).update({
            LeagueTable.Draws: LeagueTable.Draws + 1,
            LeagueTable.Points: LeagueTable.Points + 1,
            LeagueTable.GoalsFor: LeagueTable.GoalsFor + home_goals,
            LeagueTable.GoalsAgainst: LeagueTable.GoalsAgainst + away_goals,
            LeagueTable.Played: LeagueTable.Played + 1
        }, synchronize_session=False)

        db.query(LeagueTable).filter(LeagueTable.Save == save_id, LeagueTable.Team == away_team).update({
            LeagueTable.Draws: LeagueTable.Draws + 1,
            LeagueTable.Points: LeagueTable.Points + 1,
            LeagueTable.GoalsFor: LeagueTable.GoalsFor + away_goals,
            LeagueTable.GoalsAgainst: LeagueTable.GoalsAgainst + home_goals,
            LeagueTable.Played: LeagueTable.Played + 1
        }, synchronize_session=False)
        
    db.commit()
        
    return {"result":result_dict[match_result],"home_goals":home_goals,"away_goals":away_goals,"home_scorers":home_scorers.to_dict(orient="records"),"away_scorers":away_scorers.to_dict(orient="records"),"home_assisters":home_assisters.to_dict(orient="records"),"away_assisters":away_assisters.to_dict(orient="records")}
