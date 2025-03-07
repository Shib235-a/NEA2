from sqlalchemy.orm import Session
from app.models import Saves,MatchEvents,LeagueTable,Transfers
from app.schemas import SavesBase,MatchEventsBase
from fastapi.responses import JSONResponse

def create_save(db: Session, save: SavesBase):
    db_save = Saves(**save.dict())
    db.add(db_save)
    db.commit()
    db.refresh(db_save)
    
    return JSONResponse(content={
        "id": db_save.id,
        "Created": db_save.Created,
        "Updated": db_save.Updated,
        "Team": db_save.Team
    })


def get_save(db: Session, save_id: int):
    return db.query(Saves).filter(Saves.id == save_id).first()

def delete_save(db: Session, save_id: int):
    try:
        db.query(Saves).filter(Saves.id == save_id).delete()
        db.query(MatchEvents).filter(MatchEvents.Save == save_id).delete()
        db.query(LeagueTable).filter(LeagueTable.Save == save_id).delete()
        db.query(Transfers).filter(Transfers.Save == save_id).delete()
        db.commit()
    except Exception as e:
        print("Error: ", e)
        return e
    return "Save deleted successfully"

def get_saves(db: Session):
    return db.query(Saves).all()


def update_date(db: Session,  save_id:int , save: SavesBase):
    db_save = db.query(Saves).filter(Saves.id == save_id).first()
    db_save.Updated = save.Updated
    db.commit()
    db.refresh(db_save)
    return "Save updated successfully"