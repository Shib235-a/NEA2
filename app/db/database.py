from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base

URL_DATABASE = 'sqlite:///my_database.db'


engine = create_engine(URL_DATABASE)

SessionLocal = sessionmaker(bind=engine)

Base = declarative_base()

def init_db():
    from app.models import Players, Teams, Matches, Saves, MatchEvents, LeagueTable,Transfers
    Base.metadata.create_all(bind=engine)

