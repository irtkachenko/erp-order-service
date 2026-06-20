from .base import NotFoundError, ConflictError


class ClientNotFound(NotFoundError):
    def __init__(self, client_id: int) -> None:
        super().__init__(f"Client with id={client_id} not found")


class ClientConflict(ConflictError):
    pass