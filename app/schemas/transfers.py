from pydantic import BaseModel

class TransfersBase(BaseModel):
    Player: int
    From: int
    To: int
    Date: str
    Save: int
