from sqlalchemy.orm import Session
from app.models.leaguetable import LeagueTable
from app.schemas.leaguetable import LeagueTableBase

def create_leaguetable(db: Session, leaguetable: LeagueTableBase):
    db_leaguetable = LeagueTable(**leaguetable.dict())
    db.add(db_leaguetable)
    db.commit()
    db.refresh(db_leaguetable)
    return db_leaguetable

def get_leaguetable(db: Session, league_id:int):
    return db.query(LeagueTable).filter(LeagueTable.league_id == league_id).first()

def delete_leaguetable(db: Session, league_id:int):
    try:
        db.query(LeagueTable).filter(LeagueTable.league_id == league_id).delete()
        db.commit()
    except Exception as e:
        print("Error: ", e)
        return e
    return "LeagueTable deleted successfully"