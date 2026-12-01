import os
import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

print("Sound Agent: Baseline Classification (Noisy Audio) শুরু হচ্ছে...")

# ১. অডিও ফিচার ডেটাসেট লোড করা
df = pd.read_csv("datasets/audio_data/processed/audio_features.csv")

X = df.drop(columns=["label", "noise_level"])
y = df["label"]

# ২. Train-Test Split (80% Train, 20% Test)
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

# ৩. Feature Scaling
scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

# ৪. Random Forest মডেল ট্রেনিং
model = RandomForestClassifier(n_estimators=100, random_state=42)
model.fit(X_train_scaled, y_train)

# ৫. পরীক্ষা ও Accuracy নির্ণয়
y_pred = model.predict(X_test_scaled)
accuracy = accuracy_score(y_test, y_pred)

print(f"\nBaseline Sound Agent Accuracy (Before Filtering): {accuracy * 100:.2f}%")
print("\nClassification Report:")
print(classification_report(y_test, y_pred, zero_division=0))

# ৬. মডেল ও স্কেলার সেভ করা
os.makedirs("sound_agent/models", exist_ok=True)
joblib.dump(model, "sound_agent/models/sound_baseline_model.pkl")
joblib.dump(scaler, "sound_agent/models/sound_scaler.pkl")

print("Success! Baseline Sound model saved to 'sound_agent/models/sound_baseline_model.pkl'")
