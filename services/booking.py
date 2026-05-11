from datetime import datetime, timedelta
from pathlib import Path

import pandas as pd

from app.agents.priority_agent import PriorityAgent
from app.agents.scheduler_agent import SchedulerAgent
from app.services.data_loader import load_patients, load_resources


BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "output"
PATIENTS_PATH = DATA_DIR / "patient_requests.csv"
RESOURCES_PATH = DATA_DIR / "resources.csv"
SCHEDULE_PATH = OUTPUT_DIR / "optimized_schedule.csv"


def get_schedule():
    patients = load_patients(PATIENTS_PATH)
    resources = load_resources(RESOURCES_PATH)
    classified = PriorityAgent().process(patients)
    schedule = SchedulerAgent().generate_schedule(classified, resources)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    schedule.to_csv(SCHEDULE_PATH, index=False)

    return classified, schedule


def get_modalities():
    resources = load_resources(RESOURCES_PATH)
    return sorted(resources["resource_type"].dropna().unique().tolist())


def get_available_slots(modality: str, preferred_day: str, duration_minutes: int):
    _, schedule = get_schedule()
    resources = load_resources(RESOURCES_PATH)
    resource_rows = resources[resources["resource_type"] == modality]
    slots = []

    for _, resource in resource_rows.iterrows():
        resource_id = resource["resource_id"]
        if schedule.empty:
            day_schedule = schedule
        else:
            day_schedule = schedule[
                (schedule["resource"] == resource_id)
                & (schedule["preferred_day"].str.lower() == preferred_day.lower())
            ]

        busy_ranges = [
            (
                datetime.strptime(row["start_time"], "%H:%M"),
                datetime.strptime(row["end_time"], "%H:%M"),
            )
            for _, row in day_schedule.iterrows()
        ]

        current = datetime.strptime(resource["available_from"], "%H:%M")
        end = datetime.strptime(resource["available_to"], "%H:%M")
        duration = timedelta(minutes=int(duration_minutes))
        step = timedelta(minutes=15)

        while current + duration <= end:
            slot_end = current + duration
            overlaps = any(current < busy_end and slot_end > busy_start for busy_start, busy_end in busy_ranges)

            if not overlaps:
                slots.append(
                    {
                        "resource": resource_id,
                        "preferred_day": preferred_day,
                        "start_time": current.strftime("%H:%M"),
                        "end_time": slot_end.strftime("%H:%M"),
                    }
                )

            current += step

    return slots


def book_appointment(request):
    slots = get_available_slots(
        request.modality,
        request.preferred_day,
        request.duration_minutes,
    )

    selected_slot = None
    for slot in slots:
        if not request.start_time or slot["start_time"] == request.start_time:
            selected_slot = slot
            break

    if not selected_slot:
        return None

    patients = load_patients(PATIENTS_PATH)
    next_id = _next_patient_id(patients)
    new_patient = {
        "patient_id": next_id,
        "patient_name": request.patient_name,
        "modality": request.modality,
        "symptoms": request.symptoms,
        "age": request.age,
        "doctor_note": request.doctor_note,
        "duration_minutes": request.duration_minutes,
        "preferred_day": request.preferred_day,
    }

    updated_patients = pd.concat([patients, pd.DataFrame([new_patient])], ignore_index=True)
    updated_patients.to_csv(PATIENTS_PATH, index=False)

    priority, priority_score = PriorityAgent().classify_priority(new_patient)
    schedule = pd.read_csv(SCHEDULE_PATH) if SCHEDULE_PATH.exists() else pd.DataFrame()
    booked = {
        "resource": selected_slot["resource"],
        "patient_id": next_id,
        "patient": request.patient_name,
        "modality": request.modality,
        "priority": priority,
        "priority_score": priority_score,
        "preferred_day": request.preferred_day,
        "start_time": selected_slot["start_time"],
        "end_time": selected_slot["end_time"],
    }
    updated_schedule = pd.concat([schedule, pd.DataFrame([booked])], ignore_index=True)
    updated_schedule = updated_schedule.sort_values(
        ["preferred_day", "resource", "start_time"],
        kind="stable",
    )
    updated_schedule.to_csv(SCHEDULE_PATH, index=False)

    return {
        "patient": new_patient,
        "booked_slot": booked,
        "schedule": updated_schedule.to_dict(orient="records"),
    }


def _next_patient_id(patients):
    numeric_ids = (
        patients["patient_id"]
        .astype(str)
        .str.extract(r"P(\d+)", expand=False)
        .dropna()
        .astype(int)
    )
    next_number = int(numeric_ids.max()) + 1 if not numeric_ids.empty else 1
    return f"P{next_number}"
