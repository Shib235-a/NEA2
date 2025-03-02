import pandas as pd


class PreProcessor:



  teamidmaps = {
    'Bournemouth':0,
    'Arsenal':1,
    'Aston Villa':2,
    'Brentford':3,
    'Brighton':4,
    'Chelsea':5,
    'Crystal Palace':6,
    'Everton':7,
    'Fulham':8,
    'Ipswich Town':9,
    'Leicester City':10,
    'Liverpool':11,
    'Manchester City':12,
    'Manchester Utd':13,
    'Newcastle Utd':14,
    "Nott'ham Forest":15,
    'Southampton':16,
    'Tottenham':17,
    'West Ham':18,
    'Wolves':19,
    "Burnley":20,
    "Sheffield Utd":21,
    "Leeds United":22,
    "Luton Town":23,
    "Watford":24,
    "Norwich City":25
  }


  def get_team_stat_average(self,team_id,player_stats_df):
    players = player_stats_df.loc[player_stats_df['team'] == team_id]
    return {"overall":int(round(players['overall'].mean(),1)),
            "pace":int(round(players['pace'].mean(),1)),
            "shooting":int(round(players['shooting'].mean(),1)),
            "passing":int(round(players['passing'].mean(),1)),
            "dribbling":int(round(players['dribbling'].mean(),1)),
            "defending":int(round(players['defending'].mean(),1)),
            "physical":int(round(players['physical'].mean(),1))
          }

  def process(self,match_2024_df,player_performances,player_stats_df,team_df):
    stats_list = []
    missing_player_count =  0
    missing_players = []

    merged_df = pd.merge(player_performances, player_stats_df, left_on='player_name', right_on='name',how='left')

    merged_df = merged_df.drop(columns=['id','name','team','nationality','position'])
    merged_df['team_code'] = merged_df['team_name'].map(self.teamidmaps)



    for index, row in merged_df.iterrows():
      if pd.isna(row['overall']):  # Check if stats are missing
          try:
            default_values = self.get_team_stat_average(row['team_code'],player_stats_df)  # Calculate defaults dynamically
            for stat, value in default_values.items():
                merged_df.at[index, stat] = value
          except:
            default_values = self.get_team_stat_average(0,player_stats_df)
            for stat, value in default_values.items():
              merged_df.at[index, stat] = value


    match_2024_df['home_code'] = match_2024_df['home_team'].map(self.teamidmaps)
    match_2024_df['away_code'] = match_2024_df['away_team'].map(self.teamidmaps)

    for match_id in match_2024_df['match_id']:
      # Get the home and away team codes for the current match
      home_code = match_2024_df.loc[match_2024_df['match_id'] == match_id, 'home_code'].values[0]
      away_code = match_2024_df.loc[match_2024_df['match_id'] == match_id, 'away_code'].values[0]

      # Get the starting players for both teams in the match
      home_starting_players = merged_df.loc[(merged_df['match_id'] == match_id) & (merged_df['starts']) & (merged_df['team_code'] == home_code)]
      away_starting_players = merged_df.loc[(merged_df['match_id'] == match_id) & (merged_df['starts']) & (merged_df['team_code'] == away_code)]

      # Calculate the mean overall for both home and away teams
      try:
        mean_home_overall = int(round(home_starting_players['overall'].mean(),1))
        mean_away_overall = int(round(away_starting_players['overall'].mean(),1))
      except:
        print("Error")
        print(match_2024_df)
        print(merged_df.loc[merged_df['match_id']==match_id])
      # Update the match dataframe with the calculated averages
      match_2024_df.loc[match_2024_df['match_id'] == match_id, 'home_overall'] = mean_home_overall
      match_2024_df.loc[match_2024_df['match_id'] == match_id, 'away_overall'] = mean_away_overall

    match_2024_df[["home_goals", "away_goals"]] = match_2024_df["score"].str.split("–", expand=True).astype(int)


    match_2024_df["result"] = match_2024_df.apply(lambda row: 0 if row["home_goals"] > row["away_goals"] else 1 if row["home_goals"] < row["away_goals"] else 2, axis=1)

    merged_df['starts'] = merged_df['starts'].astype(int)

    match_2024_df["date"] = match_2024_df["match_id"].str.extract(r"-(\w+-\d+-\d+)-")
    match_2024_df["date"] = pd.to_datetime(match_2024_df["date"], format="%B-%d-%Y")

    merged_df["date"] = merged_df["match_id"].str.extract(r"-(\w+-\d+-\d+)-")
    merged_df["date"] = pd.to_datetime(merged_df["date"], format="%B-%d-%Y")

    opp_list = []
    for match_id in merged_df['match_id']:
      home_team = match_2024_df.loc[match_2024_df['match_id'] == match_id].values[0][1]
      away_team = match_2024_df.loc[match_2024_df['match_id'] == match_id].values[0][2]
      player = merged_df.loc[merged_df['match_id'] == match_id]
      if player.values[0][1] == home_team:
        opp_list.append(away_team)
      else:
        opp_list.append(home_team)

    merged_df['opp_code'] = opp_list
    merged_df['opp_code'] = merged_df['opp_code'].map(self.teamidmaps)


    return merged_df,match_2024_df