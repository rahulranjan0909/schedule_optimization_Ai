from pathlib import Path

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

import pandas as pd

from app.graph.workflow import run_booking_workflow, run_optimization_workflow
from app.models.schemas import BookingRequest
from app.services.booking import get_available_slots, get_modalities
from app.services.data_loader import load_patients, load_resources


BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "output"
STATIC_DIR = BASE_DIR / "static"

app = FastAPI(title="Healthcare Multi-Agent Optimization API")
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.get("/")
def home():
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/api/modalities")
def modalities():
    return {"modalities": get_modalities()}


@app.get("/api/slots")
def available_slots(
    modality: str = Query(...),
    preferred_day: str = Query(...),
    duration_minutes: int = Query(..., gt=0),
):
    return {
        "slots": get_available_slots(
            modality,
            preferred_day,
            duration_minutes,
        )
    }


@app.post("/api/book")
def book_slot(request: BookingRequest):
    graph_result = run_booking_workflow(request)
    booking = graph_result.get("booking")
    if not booking:
        raise HTTPException(
            status_code=409,
            detail="No available slot found for this modality, day, and duration.",
        )

    return booking


@app.get("/optimize")
def optimize_schedule():
    patients = load_patients(DATA_DIR / "patient_requests.csv")
    resources = load_resources(DATA_DIR / "resources.csv")

    graph_result = run_optimization_workflow(patients, resources)
    classified_patients = graph_result["classified_patients"]
    schedule = graph_result["optimized_schedule"]

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(schedule).to_csv(OUTPUT_DIR / "optimized_schedule.csv", index=False)

    return {
        "workflow": "langgraph",
        "classified_patients": classified_patients,
        "optimized_schedule": schedule,
        "insights": graph_result["insights"],
    }
