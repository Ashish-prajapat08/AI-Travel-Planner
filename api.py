import uuid
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from main import run_travel_planner
api = FastAPI(title="AI Travel Planning API")
api.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])
class TravelRequest(BaseModel):
    query: str = Field(min_length=3, max_length=4000)
    thread_id: str | None = None
@api.get("/health")
def health():
    return {"status": "ok"}
@api.post("/plan-trip")
def plan_trip(request: TravelRequest):
    try:
        return run_travel_planner(request.query, request.thread_id or str(uuid.uuid4()))
    except Exception as exc:
        raise HTTPException(status_code=502, detail="Travel planning failed") from exc
