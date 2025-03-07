import sys 
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from fastapi import FastAPI, HTTPException, Depends, status,Request,Form
from pydantic import BaseModel
from typing import Annotated
from app.db.database import engine, SessionLocal,init_db
from sqlalchemy.orm import Session
from app.api.routers import players,teams,matches,saves,matchevents,leaguetable,transfers,game,teammanagement,simulate,viewtable,viewplayerstats,transferpage
from fastapi.responses import HTMLResponse,RedirectResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from datetime import datetime
import logging
from fastapi.middleware.cors import CORSMiddleware





init_db()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

app = FastAPI(title="Premier League Simulator",
    description="Simulate a Premier League season with teams, matches, and standings.") 


# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins, or specify a list like ["http://localhost:3000"]
    allow_credentials=True,
    allow_methods=["*"],  # Allow all HTTP methods (GET, POST, etc.)
    allow_headers=["*"],  # Allow all headers
)


app.include_router(players.router)
app.include_router(teams.router)
app.include_router(matches.router)
app.include_router(saves.router)
app.include_router(matchevents.router)
app.include_router(leaguetable.router)
app.include_router(transfers.router)
app.include_router(game.router)
app.include_router(teammanagement.router)
app.include_router(simulate.router)
app.include_router(viewtable.router)
app.include_router(viewplayerstats.router)
app.include_router(transferpage.router)

app.mount("/static", StaticFiles(directory="app/static"), name="static")


templates = Jinja2Templates(directory="app/templates")



logging.basicConfig(level=logging.DEBUG)

@app.get("/")
def home(request:Request):
    try:
        return templates.TemplateResponse("home.html", {"request": request})
    except Exception as e:
        logging.error(f"Error: {e}")
        return {"error": str(e)}
    

