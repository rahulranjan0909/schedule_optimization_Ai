from app.services.llm_client import LLMClient


class InsightsAgent:
    def __init__(self, llm_client=None):
        self.llm_client = llm_client or LLMClient()

    def generate_insights(self, schedule_df):
        total_appointments = len(schedule_df)
        critical_cases = len(schedule_df[schedule_df["priority"] == "Critical"])
        recommendation = self.generate_recommendation_with_llm(
            total_appointments,
            critical_cases,
            schedule_df,
        )

        insights = {
            "total_appointments": total_appointments,
            "critical_cases": critical_cases,
            "recommendation": recommendation,
        }

        return insights

    def generate_recommendation_with_llm(
        self,
        total_appointments,
        critical_cases,
        schedule_df,
    ):
        fallback = "Increase MRI capacity on Mondays if utilization exceeds 90%."
        if schedule_df.empty:
            return "No appointments were scheduled. Review resource availability and patient requests."

        system_prompt = (
            "You are a healthcare operations analytics assistant. Return only JSON "
            "with a concise recommendation string."
        )
        user_prompt = (
            f"Total appointments: {total_appointments}\n"
            f"Critical cases: {critical_cases}\n"
            f"Schedule records: {schedule_df.to_dict(orient='records')}\n"
            "Generate one practical operational recommendation."
        )

        result = self.llm_client.chat_json(system_prompt, user_prompt)
        print("LLM Result:", result)  # Debugging outputs
        if not result:
            return fallback

        recommendation = str(result.get("recommendation", "")).strip()
        return recommendation or fallback
