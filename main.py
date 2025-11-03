from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from starlette.middleware.sessions import SessionMiddleware
from starlette.responses import RedirectResponse
from database import Base, engine
from routers import auth_router, tasks_router
from routers.auth_router import router as auth_router
from routers.tasks_router import router as tasks_router
from fastapi.templating import Jinja2Templates

import os

templates = Jinja2Templates(directory="templates")
# create DB tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Smart Task Tracker")

# Serve your static files (css, js, images) - adjust path if yours is different
app.mount("/static", StaticFiles(directory="static"), name="static")

# add session middleware (use a strong secret in production)
SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-change-me")
app.add_middleware(SessionMiddleware, secret_key=SECRET_KEY)

# include routers
app.include_router(auth_router)
app.include_router(tasks_router)

@app.get("/")
def index(request: Request):
    # simple landing page; redirect to dashboard if logged in
    if request.session.get("user_id"):
        return RedirectResponse(url="/dashboard")
    from fastapi.templating import Jinja2Templates
    templates = Jinja2Templates(directory="templates")
    return templates.TemplateResponse("index.html", {"request": request})

@app.get("/")
def home(request: Request):
    user_id = request.session.get("user_id")
    if user_id:
        return RedirectResponse(url="/dashboard")
    return templates.TemplateResponse("index.html", {"request": request})
