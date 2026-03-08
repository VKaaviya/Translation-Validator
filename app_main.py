from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from db import init_db
from routers import home, csv, dashboard, profile, result, report, auth, ask

app = FastAPI()

init_db()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# API routes
app.include_router(home.router)
app.include_router(csv.router)
app.include_router(dashboard.router)
app.include_router(profile.router)
app.include_router(result.router)
app.include_router(report.router)
app.include_router(auth.router)
app.include_router(ask.router)

# Frontend (VERY IMPORTANT: mount last)
app.mount("/ui", StaticFiles(directory="frontend", html=True), name="ui")
