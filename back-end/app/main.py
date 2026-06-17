import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import engine, wait_for_db
from app.models import Base
from app.api import clients, products, orders

logging.basicConfig(level=logging.INFO, format="%(levelname)s:     %(message)s")

# Wait for database to be ready, then create all tables
wait_for_db()
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Light ERP — Order Service",
    description="Модуль обліку замовлень",
    version="0.1.0",
)

# CORS — allow frontend on localhost:3000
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