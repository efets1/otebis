import os
import json
from fastapi import FastAPI, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import declarative_base, sessionmaker, Session
from kafka import KafkaProducer

# Database setup
DATABASE_URL = os.getenv("POSTGRES_URL", "postgresql://user:password@postgres:5432/ticket_db")
KAFKA_BROKER_URL = os.getenv("KAFKA_BROKER_URL", "kafka:29092")

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# SQLAlchemy Model
class Booking(Base):
    __tablename__ = "bookings"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, index=True)
    trip_id = Column(Integer, index=True)
    seat_number = Column(String)
    status = Column(String, default="PENDING")

Base.metadata.create_all(bind=engine)

# Pydantic Schemas
class BookingCreate(BaseModel):
    user_id: int
    trip_id: int
    seat_number: str

class BookingResponse(BaseModel):
    id: int
    user_id: int
    trip_id: int
    seat_number: str
    status: str
    class Config:
        from_attributes = True

from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="Booking Service")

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

import time

def get_kafka_producer():
    max_retries = 10
    retry_delay = 5
    for i in range(max_retries):
        try:
            producer = KafkaProducer(
                bootstrap_servers=[KAFKA_BROKER_URL],
                value_serializer=lambda v: json.dumps(v).encode('utf-8'),
                request_timeout_ms=10000
            )
            print("Kafka Producer connected successfully.")
            return producer
        except Exception as e:
            print(f"Kafka connection attempt {i+1} failed: {e}. Retrying in {retry_delay}s...")
            time.sleep(retry_delay)
    return None

@app.get("/")
def read_root():
    return {"message": "Welcome to Booking Service (DB & Kafka Connected)"}

@app.post("/bookings/", response_model=BookingResponse)
def book_ticket(booking: BookingCreate, db: Session = Depends(get_db)):
    # 1. Save to database
    new_booking = Booking(**booking.model_dump(), status="CONFIRMED")
    db.add(new_booking)
    db.commit()
    db.refresh(new_booking)

    # 2. Publish event to Kafka
    producer = get_kafka_producer()
    if producer:
        event = {
            "booking_id": new_booking.id,
            "user_id": new_booking.user_id,
            "trip_id": new_booking.trip_id,
            "status": new_booking.status
        }
        producer.send('booking_created', event)
        producer.flush()

    return new_booking
