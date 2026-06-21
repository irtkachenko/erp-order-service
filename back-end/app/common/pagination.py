from fastapi import Query


def get_pagination(
    skip: int = Query(
        0,
        ge=0,
        description="Number of records to skip for offset-based pagination.",
    ),
    limit: int = Query(
        50,
        ge=1,
        le=200,
        description="Maximum number of records per page (1–200).",
    ),
) -> dict[str, int]:
    """Reusable pagination dependency that returns a plain dict.

    Usage in a router::

        @router.get("/")
        def list_items(
            pagination: dict = Depends(get_pagination),
            db: Session = Depends(get_db),
        ):
            return service.get_all(db, **pagination)
    """
    return {"skip": skip, "limit": limit}