from sqlalchemy import Boolean, Column, ForeignKey, Integer, String
from app.db.database import Base

class LeagueTable(Base):
    __tablename__ = 'leaguetable'

    id = Column(Integer, primary_key=True, index=True)
    Team = Column(Integer, ForeignKey('teams.id'))
    Save = Column(Integer, ForeignKey('saves.id'))
    Played = Column(Integer)
    Points  = Column(Integer)
    Wins = Column(Integer)
    Draws = Column(Integer)
    Losses = Column(Integer)
    GoalDifference = Column(Integer)
    GoalsFor = Column(Integer)
    GoalsAgainst = Column(Integer)
