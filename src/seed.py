from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.orm import Session

from src.database import SessionLocal
from src.models import Category

DEFAULT_CATEGORIES: list[dict[str, str]] = [
    # Expense categories
    {"name": "Food & Dining", "type": "expense"},
    {"name": "Rent & Housing", "type": "expense"},
    {"name": "Utilities", "type": "expense"},
    {"name": "Transportation", "type": "expense"},
    {"name": "Shopping", "type": "expense"},
    {"name": "Entertainment", "type": "expense"},
    {"name": "Healthcare", "type": "expense"},
    {"name": "Other", "type": "expense"},
    # Income categories
    {"name": "Salary", "type": "income"},
    {"name": "Freelance", "type": "income"},
    {"name": "Investments", "type": "income"},
    {"name": "Gifts", "type": "income"},
    {"name": "Other", "type": "income"},
]


def seed_categories(db: Session) -> int:
    stmt = (
        pg_insert(Category)
        .values(DEFAULT_CATEGORIES)
        .on_conflict_do_nothing(index_elements=["name", "type"])
    )
    result = db.execute(stmt)
    db.commit()
    return result.rowcount or 0


def main() -> None:
    with SessionLocal() as db:
        inserted = seed_categories(db)
        print(f"Category seed complete. Newly inserted rows: {inserted}")


if __name__ == "__main__":
    main()