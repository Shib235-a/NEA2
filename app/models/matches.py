from sqlalchemy import Boolean, Column, ForeignKey, Integer, String
from app.db.database import Base

class Matches(Base):
    __tablename__ = 'matches'

    id = Column(Integer, primary_key=True, index=True)
    HomeTeam = Column(Integer, ForeignKey('teams.id'))
    AwayTeam = Column(Integer, ForeignKey('teams.id'))
    Date = Column(String(50))