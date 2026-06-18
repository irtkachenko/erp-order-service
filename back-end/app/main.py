import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import engine, wait_for_db
from app.models import Base
from app.api import clients, products, orders

logging.basicConfig(level=logging.INFO, format="%(levelname)s:     %(message)s")

# 🚀 Створюємо lifespan-контекст для управління запуском та зупинкою додатка
@asynccontextmanager
async def lifespan(app: FastAPI):
    wait_for_db()
    Base.metadata.create_all(bind=engine)
    logging.info("Database tables verified/created successfully.")
    
    yield 
    
    logging.info("Shutting down application...")

app = FastAPI(
    title="Light ERP — Order Service",
    description="Модуль обліку замовлень",
    version="0.1.0",
    lifespan=lifespan, 
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(clients.router)
app.include_router(products.router)
app.include_router(orders.router)


@app.get("/health", tags=["health"])
def health_check():
    return {"status": "ok"}