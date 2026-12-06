from fastapi import FastAPI

app = FastAPI(title="Spend-Scope API")


@app.get("/health")
def health_check():
    return {"status": "ok"}