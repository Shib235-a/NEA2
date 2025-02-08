from sqlalchemy import Boolean, Column, ForeignKey, Integer, String,DateTime
from app.db.database import Base

class Saves(Base):
    __tablename__ = 'saves'

    id = Column(Integer, primary_key=True, index=True)
    Created = Column(String(50))
    Updated = Column(String(50))
    Team = Column(Integer, ForeignKey('teams.id'))