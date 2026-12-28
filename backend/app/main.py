from fastapi import FastAPI

app = FastAPI(title="JuniCV")


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
