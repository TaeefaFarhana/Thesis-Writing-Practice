import os
import joblib
import matplotlib.pyplot as plt
import pandas as pd
from sklearn.metrics import ConfusionMatrixDisplay, accuracy_score, confusion_matrix, f1_score, precision_score, recall_score

print("Space Agent Model Evaluation শুরু হচ্ছে...")

# ১. Test ডেটা ও ট্রেনিং করা মডেল লোড করা
X_test = pd.read_csv("datasets/nasa_data/processed/X_test.csv")
y_test = pd.read_csv("datasets/nasa_data/processed/y_test.csv").values.ravel()
model = joblib.load("space_agent/models/space_rf_model.pkl")

# ২. Prediction এবং মেট্রিক্স হিসাব করা
y_pred = model.predict(X_test)

metrics = {
    "Agent": "Space Agent (Random Forest)",
    "Accuracy": round(accuracy_score(y_test, y_pred), 4),
    "Precision": round(precision_score(y_test, y_pred, zero_division=0), 4),
    "Recall": round(recall_score(y_test, y_pred, zero_division=0), 4),
    "F1_Score": round(f1_score(y_test, y_pred, zero_division=0), 4),
}

# ৩. ফলাফল টেবিল হিসেবে CSV-তে সেভ করা (থিসিসের জন্য)
os.makedirs("results/tables", exist_ok=True)
metrics_df = pd.DataFrame([metrics])
metrics_df.to_csv("results/tables/space_agent_metrics.csv", index=False)
print("\nEvaluation Metrics:")
print(metrics_df)

# ৪. Confusion Matrix গ্রাফ তৈরি ও সেভ করা
os.makedirs("results/graphs", exist_ok=True)
cm = confusion_matrix(y_test, y_pred)
disp = ConfusionMatrixDisplay(
    confusion_matrix=cm, display_labels=["Safe (0)", "Hazardous (1)"]
)
disp.plot(cmap="Blues")
plt.title("Space Agent - Confusion Matrix")
plt.savefig(
    "results/graphs/space_confusion_matrix.png", dpi=300, bbox_inches="tight"
)
plt.close()

# ৫. Feature Importance গ্রাফ তৈরি ও সেভ করা (কোন ফিচার সবচেয়ে গুরুত্বপূর্ণ)
importances = pd.Series(model.feature_importances_, index=X_test.columns)
importances.sort_values().plot(kind="barh", color="teal")
plt.title("Space Agent - Feature Importance")
plt.xlabel("Importance Score")
plt.savefig(
    "results/graphs/space_feature_importance.png", dpi=300, bbox_inches="tight"
)
plt.close()

print("\nSuccess! ফলাফল ও গ্রাফ নিচের ফোল্ডারগুলোতে সেভ হয়েছে:")
print("- Table: results/tables/space_agent_metrics.csv")
print("- Graphs: results/graphs/space_confusion_matrix.png & space_feature_importance.png")
