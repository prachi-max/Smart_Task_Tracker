from fastapi import APIRouter, Request, Form, Depends
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from starlette.status import HTTP_302_FOUND
from deps import get_db
import crud

router = APIRouter(prefix="/auth", tags=["auth"])
templates = Jinja2Templates(directory="templates")

@router.get("/register")
def register_get(request: Request):
    return templates.TemplateResponse("register.html", {"request": request})

@router.post("/register")
def register_post(request: Request, username: str = Form(...), email: str = Form(...), password: str = Form(...), db: Session = Depends(get_db)):
    # basic uniqueness checks
    if crud.get_user_by_email(db, email):
        return templates.TemplateResponse("register.html", {"request": request, "error": "Email already registered"})
    if crud.get_user_by_username(db, username):
        return templates.TemplateResponse("register.html", {"request": request, "error": "Username taken"})
    user = crud.create_user(db, username, email, password)
    # set session and redirect to dashboard
    request.session["user_id"] = user.id
    response = RedirectResponse(url="/dashboard", status_code=HTTP_302_FOUND)
    return response

@router.get("/login")
def login_get(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})

@router.post("/login")
def login_post(request: Request, email_or_username: str = Form(...), password: str = Form(...), db: Session = Depends(get_db)):
    user = crud.authenticate_user(db, email_or_username, password)
    if not user:
        return templates.TemplateResponse("login.html", {"request": request, "error": "Invalid credentials"})
    request.session["user_id"] = user.id
    return RedirectResponse(url="/dashboard", status_code=HTTP_302_FOUND)

@router.get("/logout")
def logout(request: Request):
    request.session.pop("user_id", None)
    return RedirectResponse(url="/", status_code=HTTP_302_FOUND)
