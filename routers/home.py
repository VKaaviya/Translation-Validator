from fastapi import APIRouter
from pydantic import BaseModel
from db import get_db

from fastapi.responses import RedirectResponse
router = APIRouter()


class Details(BaseModel):
    username: str
    password: str


@router.get("/")
def home():
    return RedirectResponse("/ui/home.html")
