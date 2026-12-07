
from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session
from sqlalchemy import text
from fastapi.middleware.cors import CORSMiddleware
from app.database.connection import get_db

from app.api.orders import router as orders_router
from app.api.customers import router as customers_router
from app.api.tickets import router as tickets_router
from app.api.approvals import router as approvals_router
from app.api.recovery import router as recovery_router
from app.api import chat
from app.api.auth import router as auth_router

app = FastAPI(
    title="Durable Agentic Customer Support",
    description="AI-powered customer support backend",
    version="1.0.0"
)
app.add_middleware(
    CORSMiddleware,

    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:5174",
        "http://127.0.0.1:5174"
    ],

    allow_credentials=False,

    allow_methods=["*"],

    allow_headers=["*"]
)

# Register API routers
app.include_router(orders_router)
app.include_router(customers_router)
app.include_router(tickets_router)
app.include_router(approvals_router)
app.include_router(recovery_router)
app.include_router(chat.router)
app.include_router(auth_router)


@app.get("/")
def root():
    return {
        "message": "Customer Support API is running!"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy"
    }


@app.get("/health/db")
def database_health(db: Session = Depends(get_db)):
    result = db.execute(text("SELECT 1"))

    return {
        "database": "connected",
        "test_query_result": result.scalar()
    }
