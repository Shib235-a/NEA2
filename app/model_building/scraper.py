from bs4 import BeautifulSoup as bs
import requests
import pandas as pd
import numpy as np
import time
from app.db.loading.webscraper import WebScraper
import random


class DataScraper(WebScraper):

    def __init__(self,base_url,table_name):
        super().__init__(base_url,table_name)
        self.match_titles = ['match_id','home_team','away_team','score','match_link']
        self.player_titles = ['match_id','team_name','player_name','goals','assists','red_cards','starts']
        self.matches_list = []
        self.players_list = []
        self.teamidmaps = {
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

        def load_data(self):
            page = self.get_page(self.base_url)
            soup = self.get_soup(page)
            matches_table = soup.find('table')  # Table ID might change, inspect page source

            if matches_table:
                for row in matches_table.find_all('tr')[1:]:
                    cols = row.find_all('td')

                    if len(cols) > 0:
                        home_team = cols[3].text.strip()
                        away_team = cols[7].text.strip()
                        score_cell = cols[5].find('a')

                        if score_cell:
                            score = score_cell.text.strip()
                            match_link = "https://fbref.com" + score_cell['href']
                            match_id = match_link.split("/")[-1]  # Unique match identifier

                            self.matches_list.append((match_id, home_team, away_team, score, match_link))
            
            for match_id, home_team, away_team, score, match_link in self.matches_list:
                print(f"Scraping match: {home_team} vs {away_team} ({match_link})")
                headers = {'User-Agent': random.choice(self.user_agents)}
                match_page = self.get_page(match_link)
                match_soup = self.get_soup(match_page)

                # Get lineups
                divs = match_soup.select("div.table_container.tabbed.current")[:2]
                lineups = [div.find("table") for div in divs]
                count = 0

                for lineup in lineups:  # First two tables (Home & Away teams)
                    team_name = lineup.find('caption').text.strip().removesuffix(' Player Stats Table')
                    players = lineup.find_all('tr')[2:]  # Skip header row

                    starters = match_soup.find_all("table")[count]
                    player_rows  = starters.find_all("tr")
                    starting_lineup = []
                    bench = []
                    starts= True
                    for player in player_rows[1:]:
                        try:
                            if starts:
                                starting_lineup.append(player.find("a").text)
                            else:
                                bench.append(player.find("a").text)
                        except:
                            starts = False

                    count += 1
                    for player_row in players:
                        if player_row.find('a') is None:
                            break
                        cols = player_row.find_all('td')
                        if len(cols) > 0:
                            player_name = player_row.find('a').text.strip()
                            goals = cols[5].text.strip()
                            assists = cols[6].text.strip()
                            red_card = cols[12].text.strip()
                            starting = player_name in starting_lineup
                            print((player_name,goals,assists,red_card,starting))
                            self.players_list.append((match_id, team_name, player_name, goals, assists, red_card,starting))

                time.sleep(4)  # Avoid being blocked
            
            match_df = pd.DataFrame(self.matches_list, columns=self.match_titles)
            player_df = pd.DataFrame(self.players_list, columns=self.player_titles)

            self.to_csv(match_df, f'matches{self.table_name}')
            self.to_csv(player_df, f'players{self.table_name}')


urls = {
    'https://fbref.com/en/comps/9/schedule/Premier-League-Scores-and-Fixtures': "",
    'https://fbref.com/en/comps/9/2023-2024/schedule/2023-2024-Premier-League-Scores-and-Fixtures' :"_23",
    'https://fbref.com/en/comps/9/2022-2023/schedule/2022-2023-Premier-League-Scores-and-Fixtures' : "_22",
    'https://fbref.com/en/comps/9/2021-2022/schedule/2021-2022-Premier-League-Scores-and-Fixtures' : "_21",
}


if __name__ == '__main__':
    for url, suffix in urls.items():
        scraper = DataScraper(url, suffix)
        scraper.load_data()
        time.sleep(10)
