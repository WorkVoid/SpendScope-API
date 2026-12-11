from datetime import UTC, datetime
from datetime import date as DateType
from uuid import UUID

from fastapi import APIRouter, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from src.dependencies import CurrentUser, DbSession
from src.models import Category, Transaction
from src.schemas import (
    TransactionCreate,
    TransactionResponse,
    TransactionType,
    TransactionUpdate,
)

router = APIRouter(prefix="/transactions", tags=["transactions"])


def _validate_category_and_type(
    db: DbSession,
    category_id: int,
    tx_type: TransactionType,
) -> Category:
    category = db.scalar(select(Category).where(Category.id == category_id))
    if category is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found",
        )
    if category.type != tx_type:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=(
                f"Category '{category.name}' has type '{category.type}', "
                f"which does not match transaction type '{tx_type}'"
            ),
        )
    return category


def _get_user_transaction(
    db: DbSession,
    user_id: int,
    transaction_id: UUID,
) -> Transaction:
    transaction = db.scalar(
        select(Transaction).where(
            Transaction.id == transaction_id,
            Transaction.user_id == user_id,
        )
    )
    if transaction is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Transaction not found",
        )
    return transaction


@router.post(
    "",
    response_model=TransactionResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_transaction(
    payload: TransactionCreate,
    current_user: CurrentUser,
    db: DbSession,
) -> Transaction:
    _validate_category_and_type(db, payload.category_id, payload.type)

    transaction = Transaction(
        user_id=current_user.id,
        category_id=payload.category_id,
        type=payload.type,
        amount=payload.amount,
        date=payload.date,
        note=payload.note,
    )
    db.add(transaction)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Invalid transaction data or category/type mismatch",
        )
    db.refresh(transaction)
    return transaction


@router.get("", response_model=list[TransactionResponse])
def list_transactions(
    current_user: CurrentUser,
    db: DbSession,
    type: TransactionType | None = None,
    category_id: int | None = Query(default=None, gt=0),
    start_date: DateType | None = None,
    end_date: DateType | None = None,
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
) -> list[Transaction]:
    if start_date is not None and end_date is not None and start_date > end_date:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="start_date cannot be after end_date",
        )

    stmt = select(Transaction).where(Transaction.user_id == current_user.id)

    if type is not None:
        stmt = stmt.where(Transaction.type == type)
    if category_id is not None:
        stmt = stmt.where(Transaction.category_id == category_id)
    if start_date is not None:
        stmt = stmt.where(Transaction.date >= start_date)
    if end_date is not None:
        stmt = stmt.where(Transaction.date <= end_date)

    stmt = (
        stmt.order_by(Transaction.date.desc(), Transaction.created_at.desc())
        .limit(limit)
        .offset(offset)
    )
    return list(db.scalars(stmt).all())


@router.get("/{transaction_id}", response_model=TransactionResponse)
def get_transaction(
    transaction_id: UUID,
    current_user: CurrentUser,
    db: DbSession,
) -> Transaction:
    return _get_user_transaction(db, current_user.id, transaction_id)


@router.patch("/{transaction_id}", response_model=TransactionResponse)
def update_transaction(
    transaction_id: UUID,
    payload: TransactionUpdate,
    current_user: CurrentUser,
    db: DbSession,
) -> Transaction:
    transaction = _get_user_transaction(db, current_user.id, transaction_id)
    update_data = payload.model_dump(exclude_unset=True)

    if not update_data:
        return transaction

    effective_category_id = update_data.get("category_id", transaction.category_id)
    effective_type = update_data.get("type", transaction.type)

    if "category_id" in update_data or "type" in update_data:
        _validate_category_and_type(db, effective_category_id, effective_type)

    for field, value in update_data.items():
        setattr(transaction, field, value)

    transaction.updated_at = datetime.now(UTC)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Invalid transaction data or category/type mismatch",
        )
    db.refresh(transaction)
    return transaction


@router.delete("/{transaction_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_transaction(
    transaction_id: UUID,
    current_user: CurrentUser,
    db: DbSession,
) -> None:
    transaction = _get_user_transaction(db, current_user.id, transaction_id)
    db.delete(transaction)
    db.commit()