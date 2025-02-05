from sqlalchemy.orm import Session
from app.models.matches import Matches
from app.schemas.matches import MatchesBase

def create_match(db: Session, match: MatchesBase):
    db_match = Matches(**match.dict())
    db.add(db_match)
    db.commit()
    db.refresh(db_match)
    return db_match

def get_matches(db: Session, match_id:int):
    return db.query(Matches).filter(Matches.match_id == match_id).first()

def delete_matches(db: Session, match_id:int):
    try:
        db.query(Matches).filter(Matches.match_id == match_id).delete()
        db.commit()
    except Exception as e:
        print("Error: ", e)
        return e
    return "Match deleted successfully"