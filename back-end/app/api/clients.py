from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas import ClientCreate, ClientResponse
from app.repositories import client_repo

router = APIRouter(prefix="/clients", tags=["clients"])


@router.get("/", response_model=list[ClientResponse])
def list_clients(db: Session = Depends(get_db)):
    clients = client_repo.get_all_clients(db)
    return [ClientResponse.model_validate(c) for c in clients]


@router.post("/", response_model=ClientResponse, status_code=201)
def create_client(schema: ClientCreate, db: Session = Depends(get_db)):
    client = client_repo.create_client(db, schema)
    return ClientResponse.model_validate(client)
