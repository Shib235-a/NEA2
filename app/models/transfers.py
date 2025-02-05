from sqlalchemy import Boolean, Column, ForeignKey, Integer, String
from app.db.database import Base

class Transfers(Base):
    __tablename__ = 'transfers'

    id = Column(Integer, primary_key=True, index=True)
    Player = Column(Integer, ForeignKey('players.id'))
    From = Column(Integer, ForeignKey('teams.id'))
    To = Column(Integer, ForeignKey('teams.id'))
    Date = Column(String(50))
    Save = Column(Integer, ForeignKey('saves.id'))
