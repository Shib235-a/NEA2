from pydantic import BaseModel


class PlayersBase(BaseModel):
    name: str
    position: str
    overall: int
    pace: int
    shooting: int
    passing: int
    dribbling: int
    defending: int
    physical: int
    nationality: str
    team: int
