from sqlalchemy.orm import Session
import models
from passlib.context import CryptContext
import crud

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# user helpers
def get_user_by_email(db: Session, email: str):
    return db.query(models.User).filter(models.User.email == email).first()

def get_user_by_username(db: Session, username: str):
    return db.query(models.User).filter(models.User.username == username).first()

def create_user(db: Session, username: str, email: str, password: str):
    # bcrypt only allows up to 72 bytes for hashing
    password = password[:50]
    hashed = pwd_context.hash(password)
    db_user = models.User(username=username, email=email, hashed_password=hashed)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

def verify_password(plain: str, hashed: str):
    return pwd_context.verify(plain, hashed)

def authenticate_user(db: Session, email_or_username: str, password: str):
    user = get_user_by_email(db, email_or_username) or get_user_by_username(db, email_or_username)
    if not user:
        return None
    if not verify_password(password, user.hashed_password):
        return None
    return user

# tasks
def create_user(db: Session, username: str, email: str, password: str):
    # ensure password stays under bcrypt's 72-byte limit
    password = password.encode("utf-8")[:72].decode("utf-8", errors="ignore")
    hashed = pwd_context.hash(password)
    db_user = models.User(username=username, email=email, hashed_password=hashed)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


# tasks
def create_task(db: Session, owner_id: int, title: str, description: str | None = None, category: str | None = None):
    t = models.Task(
        title=title,
        description=description,
        category=category,
        owner_id=owner_id
    )
    db.add(t)
    db.commit()
    db.refresh(t)
    return t




def get_tasks_for_user(db: Session, owner_id: int):
    return db.query(models.Task).filter(models.Task.owner_id == owner_id).order_by(models.Task.created_at.desc()).all()

def get_task(db: Session, owner_id: int, task_id: int):
    return db.query(models.Task).filter(models.Task.owner_id == owner_id, models.Task.id == task_id).first()

def toggle_task_complete(db: Session, task, val: bool):
    task.is_completed = val
    db.add(task)
    db.commit()
    db.refresh(task)
    return task

def delete_task(db: Session, task):
    db.delete(task)
    db.commit()
    return True
