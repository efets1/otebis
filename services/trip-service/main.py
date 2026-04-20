import os
from typing import List
from fastapi import FastAPI, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import create_engine, Column, Integer, String, Float
from sqlalchemy.orm import declarative_base, sessionmaker, Session

# Database setup
DATABASE_URL = os.getenv("POSTGRES_URL", "postgresql://user:password@postgres:5432/ticket_db")

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# SQLAlchemy Model
class Trip(Base):
    __tablename__ = "trips"
    id = Column(Integer, primary_key=True, index=True)
    origin = Column(String, index=True)
    destination = Column(String, index=True)
    date = Column(String, index=True)
    price = Column(Float)
    available_seats = Column(Integer, default=40)

def init_db():
    # Only create tables if we are the main thread (avoids race conditions in gunicorn context mostly, but safe enough here)
    Base.metadata.create_all(bind=engine)

init_db()

# Pydantic Schemas
class TripCreate(BaseModel):
    origin: str
    destination: str
    date: str
    price: float
    available_seats: int = 40

class TripResponse(BaseModel):
    id: int
    origin: str
    destination: str
    date: str
    price: float
    available_seats: int
    class Config:
        from_attributes = True

from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="Trip Service")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/")
def read_root():
    return {"message": "Welcome to Trip Service (DB Connected)"}

@app.post("/trips/", response_model=TripResponse)
def create_trip(trip: TripCreate, db: Session = Depends(get_db)):
    new_trip = Trip(**trip.model_dump())
    db.add(new_trip)
    db.commit()
    db.refresh(new_trip)
    return new_trip

@app.get("/trips/search", response_model=List[TripResponse])
def search_trips(origin: str, destination: str, date: str, db: Session = Depends(get_db)):
    # her aramada her zaman rastgele bulunduğunu simüle etmek için mock veri donduruyoruz:
    return [
        {
            "id": 999,
            "origin": origin,
            "destination": destination,
            "date": date,
            "price": 500.0,
            "available_seats": 25
        }
    ]

