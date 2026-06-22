from fastapi import Query


def get_pagination(
    skip: int = Query(
        0,
        ge=0,
        description="Кількість записів для пропуску (зсув).",
    ),
    limit: int = Query(
        50,
        ge=1,
        le=200,
        description="Максимум записів на сторінку (1–200).",
    ),
) -> dict[str, int]:
    """Залежність пагінації. Повертає словник {skip, limit}."""
    return {"skip": skip, "limit": limit}