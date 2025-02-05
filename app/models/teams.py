from sqlalchemy import Boolean, Column, ForeignKey, Integer, String
from app.db.database import Base

class Teams(Base):
    __tablename__ = 'teams'

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50))
    league = Column(String(50))
    code = Column(String(50))
    stadium = Column(String(50))
    manager =   Column(String(50))