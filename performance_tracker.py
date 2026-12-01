from datetime import datetime
import os
import pandas as pd


class PerformanceTracker:

    def __init__(self, log_path="results/tables/adaptive_system_logs.csv"):
        self.log_path = log_path
        os.makedirs(os.path.dirname(self.log_path), exist_ok=True)
        self.logs = []

    def log_event(
        self, agent_name, mode_used, prediction, confidence, status_note
    ):
        entry = {
            "Timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "Agent": agent_name,
            "Active_Mode": mode_used,
            "Prediction": prediction,
            "Confidence": round(float(confidence), 4),
            "System_Action": status_note,
        }
        self.logs.append(entry)
        return entry

    def save_logs(self):
        df = pd.DataFrame(self.logs)
        df.to_csv(self.log_path, index=False)
        print(
            f"\nSuccess! মোট {len(df)}টি মাল্টি-এজেন্ট ইভেন্ট লগ '{self.log_path}' ফাইলে সেভ হয়েছে।"
        )
        return df


if __name__ == "__main__":
    # প্রাথমিক টেস্ট
    tracker = PerformanceTracker()
    tracker.log_event(
        "System_Init", "Standby", "None", 1.0, "Performance Tracker Initialized"
    )
    tracker.save_logs()
