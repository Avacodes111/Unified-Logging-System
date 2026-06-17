from fastapi import FastAPI
from pydantic import BaseModel
from logger import UnifiedLogger

app = FastAPI(title="Unified Logging API")


class LogRequest(BaseModel):
    module_name: str
    event_type: str
    payload: dict = {}


@app.post("/log")
def create(req: LogRequest):
    logger = UnifiedLogger(req.module_name)
    entry = logger.log(req.event_type, req.payload)
    return {"status": "logged", "entry": entry}


@app.get("/logs")
def fetch(module: str | None = None, limit: int = 50):
    logger = UnifiedLogger("api")
    return {"logs": logger.fetch(module=module, limit=limit)}


@app.get("/health")
def health():
    return {"status": "ok"}