from sqlalchemy.orm import Session
from app.models.matchevents import MatchEvents
from app.schemas.matchevents import MatchEventsBase

def create_matchevent(db: Session, matchevent: MatchEventsBase):
    db_matchevent = MatchEvents(**matchevent.dict())
    db.add(db_matchevent)
    db.commit()
    db.refresh(db_matchevent)
    return db_matchevent

def get_matchevents(db: Session, matchevent_id:int):
    return db.query(MatchEvents).filter(MatchEvents.matchevent_id == matchevent_id).first()

def delete_matchevents(db: Session, matchevent_id:int):
    try:
        db.query(MatchEvents).filter(MatchEvents.matchevent_id == matchevent_id).delete()
        db.commit()
    except Exception as e:
        print("Error: ", e)
        return e
    return "MatchEvent deleted successfully"
