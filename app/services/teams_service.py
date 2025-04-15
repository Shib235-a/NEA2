from sqlalchemy.orm import Session
from app.models.teams import Teams
from app.schemas.teams import TeamsBase

def create_team(db: Session, team: TeamsBase):
    db_team = Teams(**team.dict())
    db.add(db_team)
    db.commit()
    db.refresh(db_team)
    return db_team

def get_teams(db: Session):
    return db.query(Teams).all()

def get_team(db: Session, team_id:int):
    return db.query(Teams).filter(Teams.id == team_id).first()

def delete_teams(db: Session, team_id:int):
    try:
        team   = db.query(Teams).filter(Teams.id == team_id).first()
        if not team:
            return "Team not found"
        db.query(Teams).filter(Teams.id == team_id).delete()
        db.commit()
    except Exception as e:
        print("Error: ", e)
        return e
    return "Team deleted successfully"
