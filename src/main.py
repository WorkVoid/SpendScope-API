from fastapi import FastAPI

from src.routers.auth import router as auth_router

app = FastAPI(title="Spend-Scope API")

app.include_router(auth_router)


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}