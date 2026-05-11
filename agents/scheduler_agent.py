from app.services.optimizer import SchedulerOptimizer


class SchedulerAgent:
    def __init__(self):
        self.optimizer = SchedulerOptimizer()

    def generate_schedule(self, patients_df, resources_df):
        return self.optimizer.optimize(patients_df, resources_df)
