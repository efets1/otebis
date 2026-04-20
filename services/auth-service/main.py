from fastapi import FastAPI

app = FastAPI(title="Auth Service")

@app.get("/")
def read_root():
    return {"message": "Welcome to Auth Service"}

@app.get("/health")
def health_check():
    return {"status": "healthy"}
