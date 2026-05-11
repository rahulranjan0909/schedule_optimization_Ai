import pandas as pd
from langchain_core.tools import tool

from app.agents.insights_agent import InsightsAgent
from app.agents.priority_agent import PriorityAgent
from app.agents.scheduler_agent import SchedulerAgent
from app.models.schemas import BookingRequest
from app.services.booking import book_appointment, get_available_slots


@tool
def classify_patients_tool(patients: list[dict]) -> list[dict]:
    """Classify patient requests into healthcare priority levels."""
    patients_df = pd.DataFrame(patients)
    classified_df = PriorityAgent().process(patients_df)
    return classified_df.to_dict(orient="records")


@tool
def optimize_schedule_tool(
    classified_patients: list[dict],
    resources: list[dict],
) -> list[dict]:
    """Optimize the schedule for classified patients and resource availability."""
    patients_df = pd.DataFrame(classified_patients)
    resources_df = pd.DataFrame(resources)
    schedule_df = SchedulerAgent().generate_schedule(patients_df, resources_df)
    return schedule_df.to_dict(orient="records")


@tool
def generate_insights_tool(schedule: list[dict]) -> dict:
    """Generate healthcare operations insights from the optimized schedule."""
    schedule_df = pd.DataFrame(schedule)
    return InsightsAgent().generate_insights(schedule_df)


@tool
def available_slots_tool(
    modality: str,
    preferred_day: str,
    duration_minutes: int,
) -> list[dict]:
    """Find available appointment slots for the requested modality and day."""
    return get_available_slots(modality, preferred_day, duration_minutes)


@tool
def book_appointment_tool(request: dict) -> dict | None:
    """Book an appointment into a selected available slot."""
    booking_request = BookingRequest(**request)
    return book_appointment(booking_request)
