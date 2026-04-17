"""User Service Entrypoint: Full CRUD + Pydantic v2 + SQLAlchemy 2.0"""
from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy.orm import Session
from typing import List
from fastapi.middleware.cors import CORSMiddleware  # ✅ Tambah import ini
from database import Base, engine, get_db
from models import User
from schemas import UserCreate, UserUpdate, UserResponse

Base.metadata.create_all(bind=engine)

app = FastAPI(title="MediTrack User Service")

# ✅ CORS CONFIGURATION - Tambah ini setelah app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:8080",  # Frontend port (sesuaikan)
        "http://localhost:8090",
        "http://127.0.0.1:8080",
        "http://127.0.0.1:8090",
        "*",  # ⚠️ Hapus di production! Hanya untuk development
    ],
    allow_credentials=True,
    allow_methods=["*"],  # GET, POST, PUT, PATCH, DELETE
    allow_headers=["*"],  # Content-Type, Authorization, dll
)


@app.post("/api/v1/users/", response_model=UserResponse, status_code=201)
def create_user(data: UserCreate, db: Session = Depends(get_db)):
    # validate unique email
    if db.query(User).filter(User.email == data.email).first():
        raise HTTPException(400, "Email already registered")
    user = User(**data.model_dump())
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@app.get("/api/v1/users/", response_model=List[UserResponse])
def list_users(skip: int = 0, limit: int = 50, db: Session = Depends(get_db)):
    return db.query(User).offset(skip).limit(limit).all()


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
    for k, v in data.model_dump(exclude_unset=True).items():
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
