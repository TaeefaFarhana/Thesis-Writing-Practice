import os
import sys
import joblib
import numpy as np
import pandas as pd

sys.path.append(os.path.abspath(os.path.dirname(__file__)))
from performance_tracker import PerformanceTracker


class AdaptiveMultiAgentManager:

    def __init__(self):
        self.tracker = PerformanceTracker()
        self.space_model = joblib.load("space_agent/models/space_rf_model.pkl")
        self.sound_base_model = joblib.load("sound_agent/models/sound_baseline_model.pkl")
        self.sound_base_scaler = joblib.load("sound_agent/models/sound_scaler.pkl")
        self.sound_adapt_model = joblib.load("sound_agent/models/sound_adaptive_model.pkl")
        self.sound_adapt_scaler = joblib.load("sound_agent/models/sound_adaptive_scaler.pkl")

    def run_space_agent(self, space_features_df):
        preds = self.space_model.predict(space_features_df)
        probs = self.space_model.predict_proba(space_features_df)

        for i in range(len(preds)):
            pred = preds[i]
            conf = np.max(probs[i])
            label_str = "Hazardous Asteroid" if pred == 1 else "Safe Asteroid"
            action = "CRITICAL ALERT: High Risk Object!" if pred == 1 else "Normal Monitoring"
            self.tracker.log_event("Space_Agent", "Space: RandomForest", label_str, conf, action)

    def run_sound_agent(self, sound_features_df, noise_levels):
        class_names = {0: "Low Rumble", 1: "Mid Alert", 2: "High Anomaly"}

        for i in range(len(sound_features_df)):
            row = sound_features_df.iloc[[i]]
            noise = noise_levels.iloc[i]

            if noise > 0.35:
                mode = "Sound: Adaptive Filter"
                scaled_row = self.sound_adapt_scaler.transform(row)
                pred = self.sound_adapt_model.predict(scaled_row)[0]
                conf = np.max(self.sound_adapt_model.predict_proba(scaled_row))
                action = f"High Noise ({noise:.2f}) -> Adaptive Filter Active"
            else:
                mode = "Sound: Standard Mode"
                scaled_row = self.sound_base_scaler.transform(row)
                pred = self.sound_base_model.predict(scaled_row)[0]
                conf = np.max(self.sound_base_model.predict_proba(scaled_row))
                action = f"Low Noise ({noise:.2f}) -> Standard Mode"

            label_str = class_names.get(pred, "Unknown")
            self.tracker.log_event("Sound_Agent", mode, label_str, conf, action)

    def execute_pipeline(self):
        # Big Data স্কেলে ৪০০টি ইভেন্ট প্রসেস করা (১০০ Space + ৩০০ Sound)
        X_space = pd.read_csv("datasets/nasa_data/processed/X_train.csv").sample(100, replace=True, random_state=42)
        df_sound = pd.read_csv("datasets/audio_data/processed/audio_features.csv").sample(300, random_state=42)

        X_sound = df_sound.drop(columns=["label", "noise_level"])
        noise_levels = df_sound["noise_level"]

        self.run_space_agent(X_space)
        self.run_sound_agent(X_sound, noise_levels)
        self.tracker.save_logs()


if __name__ == "__main__":
    manager = AdaptiveMultiAgentManager()
    manager.execute_pipeline()
