from app.db.loading.matchscraper import MatchScraper
from app.db.loading.teamscraper import TeamScraper
from app.db.loading.playerscraper import PlayerScraper


if __name__ == "__main__":
    teams_url = 'https://fbref.com/en/country/clubs/'
    team_scraper = TeamScraper(teams_url,'teams')
    team_scraper.load_teams()
    
    matches_url = 'https://fbref.com/en/comps/9/schedule/Premier-League-Scores-and-Fixtures'
    match_scraper = MatchScraper(matches_url,'matches')
    match_scraper.load_matches()
    
    players_url = 'https://fbref.com/en/comps/9/Premier-League-Stats'
    player_scraper = PlayerScraper(players_url,'players')
    player_scraper.load_players()
    