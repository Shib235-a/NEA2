from pydantic import BaseModel

class LeagueTableBase(BaseModel):
    Team: int
    Save: int
    Played: int
    Points: int
    Wins: int
    Draws: int
    Losses: int
    GoalDifference: int
    GoalsFor: int
    GoalsAgainst: int