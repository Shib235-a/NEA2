from pydantic import BaseModel

class SavesBase(BaseModel):
    Created: str
    Updated: str
    Team: int
