from bs4 import BeautifulSoup as bs
import  requests
import pandas as pd
import numpy as np
from app.db.loading.webscraper import WebScraper
from app.db.database import engine

class MatchScraper(WebScraper):

    def __init__(self,base_url,table_name):
        super().__init__(base_url,table_name)
        self.__titles = ['id','HomeTeam','AwayTeam','Date']
        self.__match_rows = []
        self.__table_name = 'matches'
        self.__teamidmaps = {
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
    
    def load_matches(self):
        individual_rows = []
        id = 0

        page = self.get_page(self.__base_url)
        soup = self.get_soup(page)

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
                self.__match_rows.append(individual_rows)
                individual_rows = []
                id += 1
        
        self.__df = pd.DataFrame(columns = self.__titles,data=self.__match_rows)

        self.__df['HomeTeam'] = self.__df['HomeTeam'].map(self.__teamidmaps)
        self.__df['AwayTeam'] = self.__df['AwayTeam'].map(self.__teamidmaps)

    
        self.to_sql(self.__table_name)
    


