from fastapi import APIRouter
from sqlalchemy import select

from src.dependencies import DbSession
from src.models import Category
from src.schemas import CategoryResponse, TransactionType

router = APIRouter(prefix="/categories", tags=["categories"])


@router.get("", response_model=list[CategoryResponse])
def list_categories(
    db: DbSession,
    type: TransactionType | None = None,
) -> list[Category]:
    stmt = select(Category).order_by(Category.id.asc())
    if type is not None:
        stmt = stmt.where(Category.type == type)
    return list(db.scalars(stmt).all())