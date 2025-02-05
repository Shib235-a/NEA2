from sqlalchemy import Boolean, Column, ForeignKey, Integer, String
from app.db.database import Base


class Players(Base):
    __tablename__ = 'players'

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50))
    position = Column(String(50))
    overall = Column(Integer)
    pace = Column(Integer)
    shooting = Column(Integer)
    passing = Column(Integer)
    dribbling = Column(Integer)
    defending = Column(Integer)
    physical = Column(Integer)
    nationality = Column(String(50))
    team = Column(Integer, ForeignKey('teams.id'))
