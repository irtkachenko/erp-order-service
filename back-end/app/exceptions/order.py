from .base import NotFoundError, BadRequestError, ConflictError


class OrderNotFound(NotFoundError):
    def __init__(self, order_id: int) -> None:
        super().__init__(f"Order with id={order_id} not found")


class InvalidOrder(BadRequestError):
    def __init__(self, detail: str) -> None:
        super().__init__(detail)


class OrderConflict(ConflictError):
    def __init__(self, detail: str) -> None:
        super().__init__(detail)
