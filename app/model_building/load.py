import pandas as pd
from cleaner import PreProcessor
import sys 
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))
from app.db.database import engine


class Loader:

    _instance = None  # Stores the singleton instance
    _data_loaded = False  # Ensures load runs only once

    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            cls._instance = super(Loader, cls).__new__(cls)
        return cls._instance

    def __init__(self):
        if not hasattr(self, 'match_df'):  # Avoid re-initializing
            self.match_df = None
            self.player_df = None

    def __init__(self):
        self.match_df = None
        self.player_df = None



    def load(self):

        if self._data_loaded:
            return self.match_df,self.player_df

        player_stats_df = pd.read_sql("SELECT * FROM players", engine)
        team_df = pd.read_sql("SELECT * FROM teams", engine)

        match_2024_df = pd.read_csv("app/model_building/csv_files/matches.csv")
        player_2024_performances = pd.read_csv("app/model_building/csv_files/players.csv")

        match_2023_df = pd.read_csv("app/model_building/csv_files/matches_23.csv")
        player_2023_performances = pd.read_csv("app/model_building/csv_files/players_23.csv")

        match_2022_df = pd.read_csv("app/model_building/csv_files/matches_22.csv")
        player_2022_performances = pd.read_csv("app/model_building/csv_files/players_22.csv")

        DataProcessor = PreProcessor()

        player_2024_df,match_2024_df = DataProcessor.process(match_2024_df,player_2024_performances,player_stats_df,team_df)
        player_2023_df,match_2023_df = DataProcessor.process(match_2023_df,player_2023_performances,player_stats_df,team_df)
        player_2022_df,match_2022_df = DataProcessor.process(match_2022_df,player_2022_performances,player_stats_df,team_df)


        match_df = pd.concat([match_2022_df,match_2023_df,match_2024_df],ignore_index=True)
        player_df = pd.concat([player_2022_df,player_2023_df,player_2024_df],ignore_index=True)

        self.match_df = match_df
        self.player_df = player_df
        self._data_loaded = True
        
        return match_df,player_df
