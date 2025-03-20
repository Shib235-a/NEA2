from bs4 import BeautifulSoup as bs
import requests
import pandas as pd
import numpy as np
import time
import random
from app.db.loading.webscraper import WebScraper
from app.db.database import engine
import re

class PlayerScraper(WebScraper):

    def __init__(self,base_url,table_name):
        super().__init__(base_url,table_name)
        self.__table_titles = ['id','name', 'position', 'overall', 'pace', 'shooting', 'passing', 'dribbling', 'defending', 'physical', 'nationality', 'team']
        self.__stats_rows = []
        self.__teamidmap =  {
            'AFC Bournemouth':0,
            'Arsenal':1,
            'Aston Villa':2,
            'Brentford':3,
            'Brighton':4,
            'Chelsea':5,
            'Crystal Palace':6,
            'Everton':7,
            'Fulham':8,
            'Ipswich':9,
            'Leicester City':10,
            'Liverpool':11,
            'Manchester City':12,
            'Man Utd':13,
            'Newcastle Utd':14,
            "Nott'm Forest":15,
            'Southampton':16,
            'Spurs':17,
            'West Ham':18,
            'Wolves':19,
            'AJ Auxerre':20,
            'Angers SCO':21,
            'AS Monaco':22,
            'AS Saint-Étienne':23,
            'FC Nantes':24,
            'Havre AC':25,
            'LOSC Lille':26,
            'Montpellier':27,
            'OGC Nice':28,
            'OM':29,
            'OL':30,
            'Paris SG':31,
            'RC Lens':32,
            'Strasbourg':33,
            'Stade Brestois 29':34,
            'Stade de Reims':35,
            'Stade Rennais FC':36,
            'Toulouse FC':37,
            'Athletic Club':38,
            'Atlético de Madrid':39,
            'CA Osasuna':40,
            'CD Leganés':41,
            'RC Celta':42,
            'D. Alavés':43,
            'FC Barcelona':44,
            'Getafe CF':45,
            'Girona FC':46,
            'Rayo Vallecano':47,
            'RCD Espanyol':48,
            'RCD Mallorca':49,
            'Real Betis':50,
            'Real Madrid':51,
            'Real Sociedad':52,
            'R. Valladolid CF':53,
            'Sevilla FC':54,
            'UD Las Palmas':55,
            'Valencia CF':56,
            'Villarreal CF':57,
            'Milano FC':58,
            'Monza':59,
            'Fiorentina':60,
            'AS Roma':61,
            'Bergamo Calcio':62,
            'Bologna':63,
            'Cagliari':64,
            'Como':65,
            'Empoli':66,
            'Genoa':67,
            'Hellas Verona':68,
            'Lombardia FC':69,
            'Juventus':70,
            'Parma':71,
            'Latium':72,
            'SSC Napoli':73,
            'Torino':74,
            'Udinese':75,
            'Lecce':76,
            'Venezia':77,
            'Heidenheim':78,
            'Union Berlin':79,
            '1. FSV Mainz 05':80,
            'Leverkusen':81,
            'Borussia Dortmund':82,
            "M'gladbach":83,
            'Frankfurt':84,
            'FC Augsburg':85,
            'FC Bayern München':86,
            'FC St. Pauli':87,
            'Holstein Kiel':88,
            'RB Leipzig':89,
            'SC Freiburg':90,
            'SV Werder Bremen':91,
            'TSG Hoffenheim':92,
            'VfB Stuttgart':93,
            'VfL Bochum 1848':94,
            'VfL Wolfsburg':95,
            'AVS Futebol SAD':96,
            'Boavista FC':97,
            'Casa Pia AC':98,
            'Nacional':99,
            'Santa Clara':100,
            'Estrela Amadora':101,
            'Arouca':102,
            'FC Famalicão':103,
            'FC Porto':104,
            'Estoril Praia':105,
            'Gil Vicente':106,
            'Moreirense FC':107,
            'Rio Ave FC':108,
            'SC Braga':109,
            'Farense':110,
            'SL Benfica':111,
            'Sporting CP':112,
            'Vitória SC':113
        }

    def fix_player_name(self,name):
        result = ''
        for i in name:
            if  i.isdigit() or i == '#':
                pass
            else:
                result += i
        return result

    def load_players(self):

        id = 0

        for page_number in range(1,161):
            print(f'Loading in page {page_number}')
            url = self.__base_url + str(page_number)
            page = self.get_page(url)
            soup = self.get_soup(page)
            table = soup.find('table')
            column_data=table.find_all('tr')

            count = 0
            for row in column_data[1:]:
                row_data = row.find_all('td')
                individual_row_data = [data.text for data in row_data]
                img_data = row.find_all('img')[2:]
                team_data = re.split('<img alt=',str(img_data))[1:]
                if count % 3 == 0:
                    if str(' '.join(team_data[1].split(" ")[:-4])[1:-1]) in [*self.__teamidmap]:
                        individual_row_data = individual_row_data[1:12]
                        individual_row_data.pop(1)
                        individual_row_data.pop(1)
                        individual_row_data.append(' '.join(team_data[0].split(" ")[:-5])[1:-1])
                        individual_row_data.append(self.__teamidmap[str(' '.join(team_data[1].split(" ")[:-4])[1:-1])])
                        individual_row_data = [id]+individual_row_data
                        self.__stats_rows.append(individual_row_data)
                        id+=1
                count+=1


            self.__df = pd.DataFrame(data=self.__stats_rows,columns=self.__table_titles)

            self.__df[['overall', 'pace', 'shooting', 'passing', 'dribbling', 'defending', 'physical']] = self.__df[['overall', 'pace', 'shooting', 'passing', 'dribbling', 'defending', 'physical']].map(lambda x : x[3:5])
            self.__df[['overall', 'pace', 'shooting', 'passing', 'dribbling', 'defending', 'physical']] = self.__df[['overall', 'pace', 'shooting', 'passing', 'dribbling', 'defending', 'physical']].map(lambda x : int(x))

            self.__df['name'] = self.__df['name'].map(self.fix_player_name)

            self.to_sql(self.__table_name)

