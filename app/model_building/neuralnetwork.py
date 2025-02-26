import tensorflow as tf
import pandas as pd
from sklearn.preprocessing import StandardScaler
from tensorflow.keras.models import Model # type: ignore
from tensorflow.keras.layers import Input, Embedding, Flatten, Dense, Concatenate, BatchNormalization, Dropout # type: ignore
from tensorflow.keras.optimizers import Adam # type: ignore
from tensorflow.keras.callbacks import LearningRateScheduler # type: ignore
from tensorflow.keras.utils import to_categorical # type: ignore
from sklearn.utils.class_weight import compute_sample_weight
import numpy as np






class FootballPredictionModel:
    def __init__(self, sequence_length=5, match_features=6, player_features=12):
        self.sequence_length = sequence_length
        self.match_features = match_features
        self.player_features = player_features
        self.match_model = None
        self.player_model = None
        self.joint_model = None

    def calculate_team_form(self, match_df, window=5):

        df = match_df.copy(deep=True)

        home_df = df[["match_id", "home_team", "home_goals","date"]].rename(
        columns={"home_team": "team", "home_goals": "goals"}
        )

        away_df = df[["match_id", "away_team", "away_goals","date"]].rename(
        columns={"away_team": "team", "away_goals": "goals"}
        )

        combined_df = pd.concat([home_df, away_df],ignore_index=True).sort_values(by="date",ascending=True).reset_index(drop=True)

        combined_df['rolling_goals'] = combined_df.groupby("team")['goals'].shift(1).rolling(window=5,min_periods=1).mean().reset_index(drop=True)

        combined_df = combined_df.fillna(0)

        home_rolling_goals = []
        away_rolling_goals = []
        for match_id in match_df["match_id"]:
          home_team = match_df.loc[match_df['match_id'] == match_id].values[0][1]
          away_team = match_df.loc[match_df['match_id'] == match_id].values[0][2]
          home_row = combined_df.loc[(combined_df['match_id'] == match_id)&(combined_df['team'] == home_team)]
          away_row = combined_df.loc[(combined_df['match_id'] == match_id)&(combined_df['team'] == away_team)]
          home_rolling_goals.append(home_row['rolling_goals'].values[0])
          away_rolling_goals.append(away_row['rolling_goals'].values[0])

        df['home_rolling_goals'] = pd.Series(home_rolling_goals)
        df['away_rolling_goals'] = pd.Series(away_rolling_goals)


        return df


    def calculate_player_form(self, player_df, window=5):
        df = player_df.copy(deep=True)

        for stat in ["goals", "assists", "red_cards"]:
            df[f"rolling_{stat}"] = (
                df.groupby("player_name")[stat]
                .shift(1)
                .rolling(window=window, min_periods=1)
                .mean()
                .reset_index(drop=True)
            )
        df = df.fillna(0)


        return df


    def get_numerical_match_inputs(self, match_df):
        df = match_df.copy(deep=True)
        scaler = StandardScaler()
        home_ovr_norm = np.array(df['home_overall']/99.0)
        away_ovr_norm = np.array(df['away_overall']/99.0)
        home_form_norm = scaler.fit_transform(np.array(df['home_rolling_goals']).reshape(-1,1))
        away_form_norm = scaler.fit_transform(np.array(df['away_rolling_goals']).reshape(-1,1))
        num_features = np.column_stack((home_ovr_norm,away_ovr_norm,home_form_norm,away_form_norm))
        return num_features


    def get_numerical_player_inputs(self, player_df):
      df = player_df.copy(deep=True)
      scaler = StandardScaler()
      stats_norm = df[['overall','pace','shooting','passing','dribbling','defending','physical']]/99.0
      goals_norm = scaler.fit_transform(np.array(df['rolling_goals']).reshape(-1,1))
      assists_norm = scaler.fit_transform(np.array(df['rolling_assists']).reshape(-1,1))
      red_cards_norm = scaler.fit_transform(np.array(df['rolling_red_cards']).reshape(-1,1))
      numerical_features = np.column_stack((stats_norm,goals_norm,assists_norm,red_cards_norm))
      return numerical_features
      
  
    def build_match_model(self):
      home_in = Input(shape=(1,),name ="home_in")
      home_embed = Embedding(24,32,name="home_embed")(home_in)
      home_flat = Flatten()(home_embed)

      away_in = Input(shape=(1,),name ="away_in")
      away_embed = Embedding(24,32,name="away_embed")(away_in)
      away_flat = Flatten(name="away_flat")(away_embed)

      num_input = Input(shape=(4,),name = "num_in")

      combined = Concatenate()([home_flat, away_flat, num_input])
      dense_1 = Dense(64, activation='relu')(combined)
      dense_2 = Dense(32, activation='relu')(dense_1)

      result_output = Dense(3, activation='softmax',name="result_output")(dense_2)
      home_goals_output = Dense(1, activation='relu',name="home_goals_output")(dense_2)
      away_goals_output = Dense(1, activation='relu',name="away_goals_output")(dense_2)

      model = Model(inputs=[home_in, away_in, num_input], outputs=[result_output, home_goals_output,away_goals_output])

      model.compile(optimizer=Adam(),
                    loss={"result_output": "categorical_crossentropy", "home_goals_output": "mse", "away_goals_output": "mse"},
                    metrics = {"result_output": "accuracy","home_goals_output":"mae","away_goals_output":"mae"})
      
      self.match_model = model

      return model

    def build_player_model(self):
      team_in = Input(shape=(1,),name="team_in")
      team_embed = Embedding(24,32,name="team_embed")(team_in)
      team_flat = Flatten(name="team_flat")(team_embed)

      opp_in = Input(shape=(1,),name="opp_in")
      opp_embed = Embedding(24,32,name="opp_embed")(opp_in)
      opp_flat = Flatten()(opp_embed)

      numerical_input = Input(shape=(10,) )

      start_in = Input(shape=(1,),name="start_in")
      start_embed = Embedding(2,32,name="start_embed")(start_in)
      start_flat = Flatten()(start_embed)

      combined = Concatenate()([team_flat,opp_flat,numerical_input,start_flat])
      dense_1 = Dense(64,activation="relu")(combined)
      dense_2 = Dense(32,activation="relu")(dense_1)

      goals_output = Dense(1,activation="relu",name="goals_output")(dense_2)
      assists_output = Dense(1,activation="relu",name="assists_output")(dense_2)
      red_cards_output = Dense(2,activation="softmax",name="red_cards_output")(dense_2)

      model2 = Model(inputs=[team_in,opp_in,numerical_input,start_in],outputs=[goals_output,assists_output,red_cards_output])

      model2.compile(optimizer = Adam(),loss={
          "goals_output":"mse",
          "assists_output":"mse",
          "red_cards_output":"categorical_crossentropy"
      },metrics={
          "goals_output":"mae",
          "assists_output":"mae",
          "red_cards_output":"accuracy"
      })

      self.player_model = model2

      return model2


    def train_match_model(self,df):
      num_features = self.get_numerical_match_inputs(df)
      home_codes = df['home_code']
      away_codes = df['away_code']
      match_result_coded = to_categorical(df['result'],num_classes=3)
      home_goals_target = np.array(df['home_goals'])
      away_goals_target = np.array(df['away_goals'])
      self.match_model.fit(
          [home_codes,away_codes,num_features],
          [match_result_coded,home_goals_target,away_goals_target],
          epochs=125)
    

    def train_player_model(self,df):
      numerical_features = self.get_numerical_player_inputs(df)
      team_codes = df['team_code']
      opp_codes = df['opp_code']
      starts = df['starts']
      goal_target = df['goals']
      assists_target = df['assists']
      red_cards_target = to_categorical(df['red_cards'],num_classes=2)
      self.player_model.fit(
          [team_codes,opp_codes,numerical_features,starts],
          [goal_target,assists_target,red_cards_target],
          epochs=20
      )

    
    def clr_schedule(epoch, lr):
      base_lr = 0.00001
      max_lr = 0.0005
      step_size = 5  # Adjust learning rate every 5 epochs
      cycle = np.floor(1 + epoch / (2 * step_size))
      x = np.abs(epoch / step_size - 2 * cycle + 1)
      new_lr = base_lr + (max_lr - base_lr) * np.maximum(0, (1 - x))
      return new_lr


    def build_joint_model(self):
      # --- Match Inputs ---
      home_in = Input(shape=(1,), name="home_in")
      home_embed = Embedding(24, 32, name="home_embed")(home_in)
      home_flat = Flatten()(home_embed)

      away_in = Input(shape=(1,), name="away_in")
      away_embed = Embedding(24, 32, name="away_embed")(away_in)
      away_flat = Flatten()(away_embed)

      match_num_in = Input(shape=(4,), name="match_num_in")  # Extra match-level numerical data

      # --- Player Inputs ---
      team_in = Input(shape=(1,), name="team_in")
      team_embed = Embedding(24, 32, name="team_embed")(team_in)
      team_flat = Flatten()(team_embed)

      opp_in = Input(shape=(1,), name="opp_in")
      opp_embed = Embedding(24, 32, name="opp_embed")(opp_in)
      opp_flat = Flatten()(opp_embed)

      player_num_in = Input(shape=(10,), name="player_num_in")  # Player-specific numerical data

      start_in = Input(shape=(1,), name="start_in")
      start_embed = Embedding(2, 32, name="start_embed")(start_in)
      start_flat = Flatten()(start_embed)

      # --- Shared Representation ---
      shared_input = Concatenate()([home_flat, away_flat, match_num_in, team_flat, opp_flat, player_num_in, start_flat])
      shared_dense_1 = Dense(64, activation='relu')(shared_input)
      shared_dense_1 = BatchNormalization()(shared_dense_1)  # Normalize activations
      shared_dense_1 = Dropout(0.3)(shared_dense_1)
      shared_dense_2 = Dense(32, activation='relu')(shared_dense_1)
      shared_dense_2 = BatchNormalization()(shared_dense_2)
      shared_dense_2 = Dropout(0.3)(shared_dense_2)

      # --- Match Predictions ---
      match_dense = Dense(32,activation="relu")(shared_dense_2)
      result_output = Dense(3, activation='softmax', name="result_output")(match_dense)
      home_goals_output = Dense(1, activation='relu', name="home_goals_output")(match_dense)
      away_goals_output = Dense(1, activation='relu', name="away_goals_output")(match_dense)

      # --- Player Predictions ---
      player_dense = Dense(32,activation="relu")(shared_dense_2)
      goals_branch = Dense(32, activation="relu")(player_dense)
      goals_output = Dense(1, activation="relu", name="goals_output")(goals_branch)
      assists_branch = Dense(32, activation="relu")(player_dense)
      assists_output = Dense(1, activation="relu", name="assists_output")(assists_branch)
      red_cards_output = Dense(2, activation="softmax", name="red_cards_output")(player_dense)

      # --- Define Model ---
      model = Model(
          inputs=[home_in, away_in, match_num_in, team_in, opp_in, player_num_in, start_in],
          outputs=[result_output, home_goals_output, away_goals_output, goals_output, assists_output, red_cards_output]
      )

      # --- Compile Model ---
      model.compile(
          optimizer=Adam(),
          loss={
              "result_output": "categorical_crossentropy",
              "home_goals_output": "mse",
              "away_goals_output": "mse",
              "goals_output": "mse",
              "assists_output": "mse",
              "red_cards_output": "categorical_crossentropy"
          },
          metrics={
              "result_output": "accuracy",
              "home_goals_output": "mae",
              "away_goals_output": "mae",
              "goals_output": "mae",
              "assists_output": "mae",
              "red_cards_output": "accuracy"
          },
           loss_weights={
            'result_output': 1,
            'home_goals_output': 1,
            'away_goals_output': 1,
            'goals_output': 7.5,    # More weight on player goals
            'assists_output': 7.5,  # More weight on player assists
            'red_cards_output': 1.0
        }
      )

      self.joint_model = model

      return model
    

    def train_joint_model(self,joint_df):
      clr_callback = LearningRateScheduler(FootballPredictionModel.clr_schedule)

      result_weights = compute_sample_weight('balanced', joint_df['result'])
      home_goals_weights = compute_sample_weight('balanced', joint_df['home_goals'])
      away_goals_weights = compute_sample_weight('balanced', joint_df['away_goals'])
      goal_weights = compute_sample_weight('balanced', joint_df['goals'])
      assist_weights = compute_sample_weight('balanced', joint_df['assists'])
      red_card_weights = compute_sample_weight('balanced', joint_df['red_cards'])
      
      match_num_features = self.get_numerical_match_inputs(joint_df)
      player_num_features = self.get_numerical_player_inputs(joint_df)

      home_codes = joint_df['home_code']
      away_codes = joint_df['away_code']

      match_result_coded = to_categorical(joint_df['result'], num_classes=3)
      home_goals_target = np.array(joint_df['home_goals'])
      away_goals_target = np.array(joint_df['away_goals'])

      team_codes = joint_df['team_code']
      opp_codes = joint_df['opp_code']
      starts = joint_df['starts']

      goal_target = joint_df['goals']
      assists_target = joint_df['assists']
      red_cards_target = to_categorical(joint_df['red_cards'])

      self.joint_model.fit(
          [home_codes, away_codes, match_num_features, team_codes, opp_codes, player_num_features, starts],
          [match_result_coded, home_goals_target, away_goals_target, goal_target, assists_target, red_cards_target],
          epochs=20,
          sample_weight=[
              np.array([1.0 for _ in range(len(joint_df['result']))]),
              np.array([1.0 for _ in range(len(joint_df['home_goals']))]),
              np.array([1.0 for _ in range(len(joint_df['away_goals']))]),
              goal_weights + 0.2,
              assist_weights + 0.2,
              np.array([1.0 for _ in range(len(joint_df['red_cards']))])
          ],
          callbacks=[clr_callback]

          
      )