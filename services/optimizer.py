from datetime import datetime, timedelta

import pandas as pd


class SchedulerOptimizer:
    PRIORITY_RANK = {
        "Critical": 1,
        "High": 2,
        "Medium": 3,
        "Low": 4,
    }

    def optimize(self, patients_df, resources_df):
        patients_df = patients_df.copy()
        patients_df["rank"] = patients_df["priority"].map(self.PRIORITY_RANK)
        patients_df = patients_df.sort_values(["rank", "priority_score"], ascending=[True, False])

        schedule = []

        for _, resource in resources_df.iterrows():
            matching_patients = patients_df[
                patients_df["modality"] == resource["resource_type"]
            ]

            for day, day_patients in matching_patients.groupby("preferred_day", sort=False):
                current_time = datetime.strptime(resource["available_from"], "%H:%M")
                end_time = datetime.strptime(resource["available_to"], "%H:%M")

                for _, patient in day_patients.iterrows():
                    duration = timedelta(minutes=int(patient["duration_minutes"]))

                    if current_time + duration > end_time:
                        break

                    schedule.append(
                        {
                            "resource": resource["resource_id"],
                            "patient_id": patient["patient_id"],
                            "patient": patient["patient_name"],
                            "modality": patient["modality"],
                            "priority": patient["priority"],
                            "priority_score": int(patient["priority_score"]),
                            "preferred_day": day,
                            "start_time": current_time.strftime("%H:%M"),
                            "end_time": (current_time + duration).strftime("%H:%M"),
                        }
                    )

                    current_time += duration + timedelta(minutes=5)

        return pd.DataFrame(schedule)
