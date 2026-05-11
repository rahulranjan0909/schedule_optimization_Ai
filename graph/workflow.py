from typing import TypedDict

import pandas as pd
from langgraph.graph import END, StateGraph

from app.graph.tools import (
    available_slots_tool,
    book_appointment_tool,
    classify_patients_tool,
    generate_insights_tool,
    optimize_schedule_tool,
)


class HealthcareGraphState(TypedDict, total=False):
    patients: list[dict]
    resources: list[dict]
    classified_patients: list[dict]
    optimized_schedule: list[dict]
    insights: dict
    booking_request: dict
    available_slots: list[dict]
    booking: dict | None


def priority_agent_node(state: HealthcareGraphState) -> HealthcareGraphState:
    classified = classify_patients_tool.invoke({"patients": state["patients"]})
    return {"classified_patients": classified}


def scheduler_agent_node(state: HealthcareGraphState) -> HealthcareGraphState:
    schedule = optimize_schedule_tool.invoke(
        {
            "classified_patients": state["classified_patients"],
            "resources": state["resources"],
        }
    )
    return {"optimized_schedule": schedule}


def insights_agent_node(state: HealthcareGraphState) -> HealthcareGraphState:
    insights = generate_insights_tool.invoke({"schedule": state["optimized_schedule"]})
    return {"insights": insights}


def slot_agent_node(state: HealthcareGraphState) -> HealthcareGraphState:
    request = state["booking_request"]
    slots = available_slots_tool.invoke(
        {
            "modality": request["modality"],
            "preferred_day": request["preferred_day"],
            "duration_minutes": request["duration_minutes"],
        }
    )
    return {"available_slots": slots}


def booking_agent_node(state: HealthcareGraphState) -> HealthcareGraphState:
    if not state.get("available_slots"):
        return {"booking": None}

    booking = book_appointment_tool.invoke({"request": state["booking_request"]})
    return {"booking": booking}


def build_optimization_graph():
    graph = StateGraph(HealthcareGraphState)
    graph.add_node("priority_agent", priority_agent_node)
    graph.add_node("scheduler_agent", scheduler_agent_node)
    graph.add_node("insights_agent", insights_agent_node)

    graph.set_entry_point("priority_agent")
    graph.add_edge("priority_agent", "scheduler_agent")
    graph.add_edge("scheduler_agent", "insights_agent")
    graph.add_edge("insights_agent", END)

    return graph.compile()


def build_booking_graph():
    graph = StateGraph(HealthcareGraphState)
    graph.add_node("slot_agent", slot_agent_node)
    graph.add_node("booking_agent", booking_agent_node)

    graph.set_entry_point("slot_agent")
    graph.add_edge("slot_agent", "booking_agent")
    graph.add_edge("booking_agent", END)

    return graph.compile()


optimization_graph = build_optimization_graph()
booking_graph = build_booking_graph()


def run_optimization_workflow(
    patients_df: pd.DataFrame,
    resources_df: pd.DataFrame,
) -> HealthcareGraphState:
    return optimization_graph.invoke(
        {
            "patients": patients_df.to_dict(orient="records"),
            "resources": resources_df.to_dict(orient="records"),
        }
    )


def run_booking_workflow(request) -> HealthcareGraphState:
    return booking_graph.invoke({"booking_request": request.model_dump()})
