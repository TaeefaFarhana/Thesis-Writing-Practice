import os
import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report

print("Space Agent ML Model Training শুরু হচ্ছে...")

# ১. প্রসেস করা Train ও Test ডেটা লোড করা
X_train = pd.read_csv("datasets/nasa_data/processed/X_train.csv")
X_test = pd.read_csv("datasets/nasa_data/processed/X_test.csv")
y_train = pd.read_csv("datasets/nasa_data/processed/y_train.csv").values.ravel()
y_test = pd.read_csv("datasets/nasa_data/processed/y_test.csv").values.ravel()

# ২. Random Forest মডেল তৈরি ও ট্রেনিং
# class_weight="balanced" দেওয়া হয়েছে যাতে কম সংখ্যক Hazardous ডেটাও ভালোভাবে শিখতে পারে
model = RandomForestClassifier(
    n_estimators=100, random_state=42, class_weight="balanced"
)
model.fit(X_train, y_train)

# ৩. Test ডেটার ওপর মডেলের পরীক্ষা (Prediction)
y_pred = model.predict(X_test)
accuracy = accuracy_score(y_test, y_pred)

print(f"\nModel Training সম্পন্ন হয়েছে!")
print(f"Space Agent Accuracy: {accuracy * 100:.2f}%")
print("\nClassification Report:")
print(classification_report(y_test, y_pred, zero_division=0))

# ৪. ট্রেনিং করা মডেলটি সেভ করা (যাতে পরে Adaptive Manager ব্যবহার করতে পারে)
os.makedirs("space_agent/models", exist_ok=True)
model_path = "space_agent/models/space_rf_model.pkl"
joblib.dump(model, model_path)

print(f"Success! Trained model saved to '{model_path}'")

