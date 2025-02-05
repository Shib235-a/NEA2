from sqlalchemy.orm import Session
from app.models.players import Players
from app.schemas.players import PlayersBase

def create_player(db: Session, player: PlayersBase):
    db_player = Players(**player.dict())
    db.add(db_player)
    db.commit()
    db.refresh(db_player)
    return db_player

def get_player(db: Session, player_id:int):
    return db.query(Players).filter(Players.player_id == player_id).first()

def delete_player(db: Session, player_id:int):
    try:
        db.query(Players).filter(Players.player_id == player_id).delete()
        db.commit()
    except Exception as e:
        print("Player not deleted because of Error: ", e)
        return e
    return "Player deleted successfully"

