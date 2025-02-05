#DO NOT RUN AGAIN UNLESS YOU WANT TO ADD MORE TEAMS TO THE DATABASE
#DONE

from bs4 import BeautifulSoup as bs
import requests
import polars as pl
import pandas as pd
import time
from app.db.database import engine
import random

user_agents = [
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/109.0.0.0 Safari/537.36'
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/109.0.0.0 Safari/537.36'
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/108.0.0.0 Safari/537.36'
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/108.0.0.0 Safari/537.36'
    'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/108.0.0.0 Safari/537.36'
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.1 Safari/605.1.15'
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 13_1) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.1 Safari/605.1.15'
]

urls = {
    'ENG/England-Football-Clubs' : 'Premier League',
    'FRA/France-Football-Clubs' : 'Ligue 1',
    'ESP/Spain-Football-Clubs' : 'La Liga',
    'ITA/Italy-Football-Clubs' : 'Serie A',
    'GER/Germany-Football-Clubs' : 'Fußball-Bundesliga',
    'POR/Portugal-Football-Clubs' : 'Primeira Liga'
}

base_url = 'https://fbref.com/en/country/clubs/'



titles = ['id','name','league','code']
id = 0
rows = []
for j in range(6):
  headers = {'User-Agent': random.choice(user_agents)}
  url_to_load = base_url + [*urls][j]
  page = requests.get(url_to_load,headers=headers)
  soup = bs(page.text,'html.parser')
  table = soup.find("table")
  teams = table.find_all("th")[8:]
  leagues = table.find_all('td')
  for i in range(1,len(leagues),7):
    if leagues[i].text == urls[[*urls][j]] and i % 7 == 1 and leagues[i-1].text == 'M':
      team_name = teams[i//7].text
      team_code = str(teams[i//7]).split("/")[3]
      rows.append([id,team_name,leagues[i].text,team_code])
      id +=1
  time.sleep(3)


team_df = pd.DataFrame(rows,columns=titles)

team_df.to_sql('teams',con=engine,if_exists='append',index=False)