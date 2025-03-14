from bs4 import BeautifulSoup as bs
import requests
import pandas as pd
import numpy as np
import time
import random
from app.db.loading.webscraper import WebScraper
from app.db.database import engine

class TeamScraper(WebScraper):

    def __init__(self,base_url,table_name):
        super().__init__(base_url,table_name)
        self.titles = ['id','name','league','code']
        self.rows = []
        self.urls = {
            'ENG/England-Football-Clubs' : 'Premier League',
            'FRA/France-Football-Clubs' : 'Ligue 1',
            'ESP/Spain-Football-Clubs' : 'La Liga',
            'ITA/Italy-Football-Clubs' : 'Serie A',
            'GER/Germany-Football-Clubs' : 'Fußball-Bundesliga',
            'POR/Portugal-Football-Clubs' : 'Primeira Liga'
        }
    
    def load_teams(self):
        id = 0
        for j in range(6):
            headers = {'User-Agent': random.choice(self.user_agents)}
            url_to_load = self.base_url + [*self.urls][j]
            page = self.get_page(url_to_load)
            soup = self.get_soup(page)
            table = soup.find("table")
            teams = table.find_all("th")[8:]
            leagues = table.find_all('td')
            for i in range(1,len(leagues),7):
                if leagues[i].text == self.urls[[*self.urls][j]] and i % 7 == 1 and leagues[i-1].text == 'M':
                    team_name = teams[i//7].text
                    team_code = str(teams[i//7]).split("/")[3]
                    self.rows.append([id,team_name,leagues[i].text,team_code])
                    id +=1
            time.sleep(3)
        
        team_df = pd.DataFrame(self.rows,columns=self.titles)

        self.to_sql(team_df,self.table_name)


