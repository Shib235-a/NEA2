from load import Loader
from neuralnetwork import FootballPredictionModel
from sklearn.model_selection import train_test_split

match_df,player_df = Loader().load()

model = FootballPredictionModel()

match_df = model.calculate_team_form(match_df)
player_df = model.calculate_player_form(player_df)

match_train_df,match_test_df = train_test_split(match_df,test_size=0.2,random_state=41)

train_df = player_df.merge(match_train_df,on="match_id",how="left")
train_df.dropna(inplace=True)
test_df = player_df.merge(match_test_df,on="match_id",how="left")
test_df.dropna(inplace=True)

player_data = player_df.merge(match_df,on="match_id",how="left")

model.build_joint_model()

model.train_joint_model(player_data)

model.joint_model.save("predictor.keras")

