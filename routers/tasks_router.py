from fastapi import APIRouter, Request, Form, Depends, HTTPException
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from starlette.status import HTTP_302_FOUND
from deps import get_db
import crud, models

router = APIRouter(tags=["tasks"])
templates = Jinja2Templates(directory="templates")

def require_user(request: Request):
    user_id = request.session.get("user_id")
    if not user_id:
        # simple redirect to login if not logged in
        return None
    return user_id

@router.get("/dashboard")
def dashboard(request: Request, db: Session = Depends(get_db)):
    user_id = require_user(request)
    if not user_id:
        return RedirectResponse(url="/auth/login", status_code=HTTP_302_FOUND)
    tasks = crud.get_tasks_for_user(db, user_id)
    return templates.TemplateResponse("dashboard.html", {"request": request, "tasks": tasks})

@router.post("/tasks/add")
def add_task(request: Request, title: str = Form(...), description: str = Form(None), category: str = Form(None), db: Session = Depends(get_db)):
    user_id = require_user(request)
    if not user_id:
        return RedirectResponse(url="/auth/login", status_code=HTTP_302_FOUND)
    crud.create_task(db, owner_id=user_id, title=title, description=description, category=category)
    return RedirectResponse(url="/dashboard", status_code=HTTP_302_FOUND)

@router.post("/tasks/{task_id}/toggle")
def toggle_task(request: Request, task_id: int, db: Session = Depends(get_db)):
    user_id = require_user(request)
    if not user_id:
        return RedirectResponse(url="/auth/login", status_code=HTTP_302_FOUND)
    task = crud.get_task(db, user_id, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    crud.toggle_task_complete(db, task, not task.is_completed)
    return RedirectResponse(url="/dashboard", status_code=HTTP_302_FOUND)

@router.post("/tasks/{task_id}/delete")
def delete_task(request: Request, task_id: int, db: Session = Depends(get_db)):
    user_id = require_user(request)
    if not user_id:
        return RedirectResponse(url="/auth/login", status_code=HTTP_302_FOUND)
    task = crud.get_task(db, user_id, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    crud.delete_task(db, task)
    return RedirectResponse(url="/dashboard", status_code=HTTP_302_FOUND)