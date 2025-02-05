import requests
import pandas as pd
from bs4 import BeautifulSoup as bs
from app.db.database import engine


matches_url = 'https://fbref.com/en/comps/9/schedule/Premier-League-Scores-and-Fixtures'
page = requests.get(matches_url)
soup = bs(page.text,'html.parser')

match_rows = []
individual_rows = []
id = 0



table = soup.find("table")
tags = table.find_all("td")
for i in range(len(tags)):
  if 'home_team' in str(tags[i]) and str(tags[i].text) != '':
    individual_rows.append(tags[i].text)
  if 'date' in str(tags[i]) and str(tags[i].text) != '':
    individual_rows.append(tags[i].text)
  if 'away_team' in str(tags[i]) and str(tags[i].text) != '':
    individual_rows.append(tags[i].text)
    t = individual_rows[0]
    individual_rows.pop(0)
    individual_rows.append(t)
    individual_rows = [id] + individual_rows
    match_rows.append(individual_rows)
    individual_rows = []
    id += 1


match_df = pd.DataFrame(columns = ['id','HomeTeam','AwayTeam','Date'],data=match_rows)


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
    'Wolves':19
}

for i in range(match_df.shape[0]):
  match_df['HomeTeam'].loc[i] = teamidmaps[match_df['HomeTeam'].loc[i]]
  match_df['AwayTeam'].loc[i] = teamidmaps[match_df['AwayTeam'].loc[i]]


match_df.to_sql('matches',con=engine,if_exists='append',index=False)