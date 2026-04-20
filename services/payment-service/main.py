from fastapi import FastAPI

app = FastAPI(title="Payment Service")

@app.get("/")
def read_root():
    return {"message": "Welcome to Payment Service"}

@app.post("/process")
def process_payment(booking_reference: str, amount: float):
    return {
        "status": "success",
        "payment_id": "TXN-987654321",
        "booking_reference": booking_reference,
        "amount_paid": amount
    }
