from pydantic import BaseModel

class MatchEventsBase(BaseModel):
    Match: int
    Player: int
    Event: str
    Minute: int
    Team: int
    Save: int