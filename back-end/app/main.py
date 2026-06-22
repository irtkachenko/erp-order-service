import logging
import os  
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import wait_for_db
from app.api.routers import clients, products, orders
from app.api.exception_handlers import register_exception_handlers

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)

frontend_url = os.getenv("FRONTEND_URL", "http://localhost:3000")

@asynccontextmanager
async def lifespan(app: FastAPI):
    if not os.getenv("TESTING"):
        wait_for_db()
        logging.info("БД підключено. Запустіть міграції Alembic перед стартом.")
    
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
    allow_origins=[frontend_url],  
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Глобальні обробники винятків
register_exception_handlers(app)

# Роутери
app.include_router(clients.router)
app.include_router(products.router)
app.include_router(orders.router)


@app.get("/health", tags=["health"])
def health_check():
    return {"status": "ok"}
