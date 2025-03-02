import sys 
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))
import tensorflow as tf
import pandas as pd
import numpy as np
from neuralnetwork import FootballPredictionModel
from cleaner import PreProcessor
from app.db.database import engine
from sklearn.preprocessing import StandardScaler
import time

scaler = StandardScaler()

fpm = FootballPredictionModel()

model = tf.keras.models.load_model("predictor.keras")

match21_df = pd.read_csv("app/model_building/csv_files/matches_21.csv")
player21_performances = pd.read_csv("app/model_building/csv_files/players_21.csv")

player_stats_df = pd.read_sql("SELECT * FROM players", engine)
team_df = pd.read_sql("SELECT * FROM teams", engine)

DataProcessor = PreProcessor()

player_2021_df,match_2021_df = DataProcessor.process(match21_df,player21_performances,player_stats_df,team_df)

player_2021_df = fpm.calculate_player_form(player_2021_df)
match_2021_df = fpm.calculate_team_form(match_2021_df)

player_data = player_2021_df.merge(match_2021_df,on="match_id",how="left")

new_player_data = player_data.loc[(player_data["team_code"] != 24)&(player_data["team_code"] != 25)]


unique_match_ids = new_player_data["match_id"].unique()


for match_id in unique_match_ids:
    data = new_player_data[new_player_data["match_id"]==match_id]

    home_codes = data["home_code"].values
    away_codes = data["away_code"].values
    num_match_inputs = fpm.get_numerical_match_inputs(data)
    team = data["team_code"].values
    opp = data["opp_code"].values
    num_player_inputs = fpm.get_numerical_player_inputs(data)
    starts = data["starts"].values

    home_team = data["home_code"].unique()[0]
    away_team = data["away_code"].unique()[0]


    predictions = model.predict([home_codes,away_codes,num_match_inputs,team,opp,num_player_inputs,starts])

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

    data['goals_pred'] = predictions[3]
    home_scorers = data.loc[data['team_code']==home_team,["player_name","goals_pred"]].sort_values(by="goals_pred",ascending=False).iloc[:home_goals,:]
    away_scorers = data.loc[data['team_code']==away_team,["player_name","goals_pred"]].sort_values(by="goals_pred",ascending=False).iloc[:away_goals,:]

    data['assists_pred'] = predictions[4]
    home_assisters = data.loc[data['team_code']==home_team,["player_name","assists_pred"]].sort_values(by="assists_pred",ascending=False).iloc[:home_goals,:]
    away_assisters = data.loc[data['team_code']==away_team,["player_name","assists_pred"]].sort_values(by="assists_pred",ascending=False).iloc[:away_goals,:]

    print(f"Predicting match {match_id}")
    print(f"Predicted result: {home_goals} - {away_goals}")
    print(f"Predicted scorers for {home_team}:")
    print(home_scorers)
    print(f"Predicted assisters for {home_team}:")
    print(home_assisters)
    print(f"Predicted scorers for {away_team}:")
    print(away_scorers)
    print(f"Predicted assisters for {away_team}:")
    print(away_assisters)
    print("\n")
    
    time.sleep(5)




