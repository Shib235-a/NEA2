from sqlalchemy.orm import Session
from app.models.transfers import Transfers
from app.schemas.transfers import TransfersBase

def create_transfer(db: Session, transfer: TransfersBase):
    db_transfer = Transfers(**transfer.dict())
    db.add(db_transfer)
    db.commit()
    db.refresh(db_transfer)
    return db_transfer

def get_transfers(db: Session, transfer_id:int):
    return db.query(Transfers).filter(Transfers.transfer_id == transfer_id).first()

def delete_transfers(db: Session, transfer_id:int):
    try:
        db.query(Transfers).filter(Transfers.transfer_id == transfer_id).delete()
        db.commit()
    except Exception as e:
        print("Error: ", e)
        return e
    return "Transfer deleted successfully"
