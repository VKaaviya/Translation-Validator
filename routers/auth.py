from fastapi import APIRouter, HTTPException
from db import get_db

router = APIRouter(prefix="/auth")
#new user
@router.post("/signup") 
def signup(username: str, password: str):
    db = get_db()
    existing = db.execute("SELECT * FROM user WHERE username=?", (username,)).fetchone()
    if existing:
        raise HTTPException(status_code=400, detail="Username already exists")
    db.execute("INSERT INTO user(username,password) VALUES(?,?)", (username, password))
    db.commit()
    user_id = db.execute("SELECT last_insert_rowid() as id").fetchone()["id"]
    return {
    "user_id": user_id,
    "username": username
    }


#old user
@router.post("/login")
def login(username: str, password: str):
    db = get_db()
    user = db.execute(
        "SELECT id, username FROM user WHERE username=? AND password=?",
        (username, password),
    ).fetchone()

    if not user:
        raise HTTPException(401, "Invalid username or password")

    return {
        "user_id": user["id"],
        "username": user["username"]
    }
