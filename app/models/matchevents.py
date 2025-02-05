from sqlalchemy import Boolean, Column, ForeignKey, Integer, String
from app.db.database import Base

class MatchEvents(Base):
    __tablename__ = 'matchevents'

    id = Column(Integer, primary_key=True, index=True)
    Match = Column(Integer, ForeignKey('matches.id'))
    Player = Column(Integer, ForeignKey('players.id'))
    Event = Column(String(50))
    Minute = Column(Integer)
    Team = Column(Integer, ForeignKey('teams.id'))
    Save = Column(Integer, ForeignKey('saves.id'))