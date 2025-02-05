from fastapi import APIRouter, Request
from fastapi.templating import Jinja2Templates

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")

@router.get("/game/{save_id}")
async def game_page(save_id: int, request: Request):
    return templates.TemplateResponse("game.html", {"request": request, "save_id": save_id})