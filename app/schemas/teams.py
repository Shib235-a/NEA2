from pydantic import BaseModel

class TeamsBase(BaseModel):
    name: str
    league: str
    stadium: str
    manager: str