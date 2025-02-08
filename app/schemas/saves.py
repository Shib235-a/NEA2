from pydantic import BaseModel
from datetime import datetime

class SavesBase(BaseModel):
    Created: str
    Updated: str
    Team: int

