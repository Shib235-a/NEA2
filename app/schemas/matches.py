from pydantic import BaseModel


class MatchesBase(BaseModel):
    HomeTeam: int
    AwayTeam: int
    Date: str