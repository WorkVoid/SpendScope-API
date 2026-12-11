from fastapi import FastAPI

from src.routers.auth import router as auth_router
from src.routers.categories import router as categories_router
from src.routers.transactions import router as transactions_router

app = FastAPI(title="Spend-Scope API")

app.include_router(auth_router)
app.include_router(categories_router)
app.include_router(transactions_router)


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}
