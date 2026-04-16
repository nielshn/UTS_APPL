from fastapi import FastAPI, HTTPException, Depends, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List, Optional
from database import Base, engine, get_db
from models import User, UserRole
from schemas import UserCreate, UserUpdate, UserResponse
import hashlib

Base.metadata.create_all(bind=engine)
app = FastAPI(title="MediTrack User Service", version="1.0.0")

# Allow frontend served from http://localhost:8000 to call these APIs during
# local development. In production narrow this down to your domain.
app.add_middleware(
    CORSMiddleware,
    # Allow all origins during local development so frontend (python http.server)
    # can call these APIs without CORS issues. Narrow this in production.
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.post("/api/v1/users/", response_model=UserResponse, status_code=201)
def create_user(data: UserCreate, db: Session = Depends(get_db)):
    if db.query(User).filter(User.email == data.email).first():
        raise HTTPException(400, "Email already registered")
    try:
        role_enum = UserRole(data.role.lower())
    except ValueError:
        raise HTTPException(
            400, f"Invalid role. Options: {[r.value for r in UserRole]}")
    # Prepare payload for DB: accept either 'password' (raw) or
    # 'password_hash' (client-provided). If 'password' is provided,
    # hash it before storing in the password_hash field.
    payload = data.model_dump()
    # If client sent 'password', hash it (SHA-256 used for simplicity).
    if "password" in payload and payload.get("password"):
        raw = payload.pop("password")
        payload["password_hash"] = hashlib.sha256(
            raw.encode("utf-8")
        ).hexdigest()
    # If client sent password_hash directly, keep it. If neither present,
    # raise a 400.
    if "password_hash" not in payload:
        raise HTTPException(400, "Password is required")

    # payload may already contain a 'role' string from the Pydantic model;
    # remove it and set the enum value to avoid passing 'role' twice.
    payload.pop("role", None)
    payload["role"] = role_enum

    db_user = User(**payload)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


@app.get("/api/v1/users/", response_model=List[UserResponse])
def list_users(skip: int = 0, limit: int = 50, role: Optional[str] = None, db: Session = Depends(get_db)):
    q = db.query(User)
    if role:
        q = q.filter(User.role == role)
    return q.offset(skip).limit(limit).all()


@app.get("/api/v1/users/{user_id}", response_model=UserResponse)
def get_user(user_id: int, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(404, "User not found")
    return user


@app.patch("/api/v1/users/{user_id}", response_model=UserResponse)
def update_user(user_id: int, data: UserUpdate, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(404, "User not found")
    update = data.model_dump(exclude_unset=True)
    if "role" in update:
        try:
            update["role"] = UserRole(update["role"].lower())
        except ValueError:
            raise HTTPException(400, "Invalid role")
    for k, v in update.items():
        setattr(user, k, v)
    db.commit()
    db.refresh(user)
    return user


@app.delete("/api/v1/users/{user_id}", status_code=204)
def delete_user(user_id: int, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(404, "User not found")
    db.delete(user)
    db.commit()
