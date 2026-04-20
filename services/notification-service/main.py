import os
import json
import threading
import smtplib
from email.message import EmailMessage
import urllib.request
from fastapi import FastAPI
from kafka import KafkaConsumer

KAFKA_BROKER_URL = os.getenv("KAFKA_BROKER_URL", "kafka:29092")
SMTP_USER = os.getenv("SMTP_USER", "")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD", "")

app = FastAPI(title="Notification Service")

def get_user_email(user_id: int):
    try:
        # Fetch user info direct from user-service via Docker network
        req = urllib.request.Request(f"http://user-service:8000/users/{user_id}")
        with urllib.request.urlopen(req) as response:
            data = json.loads(response.read().decode())
            return data.get("email"), data.get("name")
    except Exception as e:
        print(f"Could not fetch user email: {e}")
        return None, None

def send_real_email(to_email: str, user_name: str, booking_id: int, trip_id: int):
    if not SMTP_USER or not SMTP_PASSWORD:
        print("⚠️ SMTP credentials not set. Simulating email instead.")
        return
    
    try:
        msg = EmailMessage()
        msg.set_content(f"Hello {user_name}!\n\nYour bus ticket booking is successful.\nBooking ID: {booking_id}\nTrip ID: {trip_id}\n\nHave a great journey!\n- Bus Ticket App")
        msg['Subject'] = 'Your Bus Ticket is Confirmed! 🚍'
        msg['From'] = SMTP_USER
        msg['To'] = to_email

        # Connect to Gmail SMTP server
        server = smtplib.SMTP_SSL("smtp.gmail.com", 465)
        server.login(SMTP_USER, SMTP_PASSWORD)
        server.send_message(msg)
        server.quit()
        print(f"📧 SUCCESS: Real email sent to {to_email}")
    except Exception as e:
        print(f"❌ ERROR: Failed to send real email: {e}")

import time

def start_kafka_consumer():
    max_retries = 20
    retry_delay = 5
    consumer = None
    
    for i in range(max_retries):
        try:
            consumer = KafkaConsumer(
                'booking_created',
                bootstrap_servers=[KAFKA_BROKER_URL],
                group_id='notification-group',
                value_deserializer=lambda m: json.loads(m.decode('utf-8')),
                api_version=(0, 10, 1),
                request_timeout_ms=30000,
                session_timeout_ms=10000,
                heartbeat_interval_ms=3000
            )
            print("Kafka Consumer connected successfully. Listening...")
            break
        except Exception as e:
            print(f"Kafka Consumer attempt {i+1} failed: {e}. Retrying in {retry_delay}s...")
            time.sleep(retry_delay)
            
    if not consumer: return

    for message in consumer:
        try:
            event = message.value
            b_id = event['booking_id']
            u_id = event['user_id']
            t_id = event['trip_id']
            
            print(f"🔔 Event Received: Booking {b_id} for User {u_id}")
            
            # 1. Fetch Email
            email, name = get_user_email(u_id)
            if email:
                print(f"  -> Found user email: {email}")
                # 2. Send Real Email
                send_real_email(email, name, b_id, t_id)
            else:
                print(f"  -> Could not find email for user {u_id}")
        except Exception as e:
            print(f"Error processing Kafka message: {e}")

@app.on_event("startup")
def startup_event():
    thread = threading.Thread(target=start_kafka_consumer, daemon=True)
    thread.start()

@app.get("/")
def read_root():
    return {"message": "Welcome to Notification Service (Real Gmail Sender Running)"}
