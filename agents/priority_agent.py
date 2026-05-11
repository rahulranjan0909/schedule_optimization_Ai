import pandas as pd

from app.services.llm_client import LLMClient


class PriorityAgent:
    VALID_PRIORITIES = {
        "Critical": 95,
        "High": 75,
        "Medium": 60,
        "Low": 30,
    }

    def __init__(self, llm_client=None):
        self.llm_client = llm_client or LLMClient()

    def classify_priority(self, patient):
        llm_result = self.classify_priority_with_llm(patient)
        if llm_result:
            return llm_result

        return self.classify_priority_with_rules(patient)

    def classify_priority_with_llm(self, patient):
        system_prompt = (
            "You are a healthcare triage assistant. Classify appointment priority "
            "as Critical, High, Medium, or Low. Return only JSON with keys "
            "priority and priority_score."
        )
        user_prompt = (
            f"Patient age: {patient['age']}\n"
            f"Modality: {patient['modality']}\n"
            f"Symptoms: {patient['symptoms']}\n"
            f"Doctor note: {patient['doctor_note']}\n"
            "Use a priority_score from 0 to 100."
        )

        result = self.llm_client.chat_json(system_prompt, user_prompt)
        if not result:
            return None

        priority = str(result.get("priority", "")).strip().title()
        if priority not in self.VALID_PRIORITIES:
            return None

        try:
            score = int(result.get("priority_score", self.VALID_PRIORITIES[priority]))
        except (TypeError, ValueError):
            score = self.VALID_PRIORITIES[priority]

        return priority, max(0, min(score, 100))

    def classify_priority_with_rules(self, patient):
        symptoms = str(patient["symptoms"]).lower()
        age = int(patient["age"])
        note = str(patient["doctor_note"]).lower()

        if "stroke" in note or "chest pain" in symptoms:
            return "Critical", 95

        if age > 60:
            return "High", 80

        if "urgent" in note:
            return "High", 75

        if "pain" in symptoms:
            return "Medium", 60

        return "Low", 30

    def process(self, patients_df):
        classified = []

        for _, patient in patients_df.iterrows():
            priority, score = self.classify_priority(patient)

            classified.append(
                {
                    "patient_id": patient["patient_id"],
                    "patient_name": patient["patient_name"],
                    "modality": patient["modality"],
                    "priority": priority,
                    "priority_score": score,
                    "duration_minutes": patient["duration_minutes"],
                    "preferred_day": patient["preferred_day"],
                }
            )

        return pd.DataFrame(classified)
