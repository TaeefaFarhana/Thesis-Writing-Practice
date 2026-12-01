import os
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

print("NASA dataset analysis & preprocessing starting...")

df = pd.read_csv("datasets/nasa_data/nasa_neo_raw.csv")
print("Dataset shape (Rows, Columns):", df.shape)

print("\nMissing Values:")
print(df.isnull().sum())

print("\nTarget Distribution (0 = Safe, 1 = Hazardous):")
print(df["is_potentially_hazardous"].value_counts())

# অপ্রয়োজনীয় কলাম বাদ দেওয়া ও Missing value পূরণ
df_clean = df.drop(columns=["id", "name"]).dropna()

# Categorical কলাম (orbiting_body) কে সংখ্যায় রূপান্তর
df_clean = pd.get_dummies(df_clean, columns=["orbiting_body"], drop_first=True)

# Feature (X) এবং Target (y) আলাদা করা
X = df_clean.drop(columns=["is_potentially_hazardous"])
y = df_clean["is_potentially_hazardous"]

# Train-Test Split (80% Train, 20% Test)
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

# Feature Scaling
scaler = StandardScaler()
X_train_scaled = pd.DataFrame(scaler.fit_transform(X_train), columns=X.columns)
X_test_scaled = pd.DataFrame(scaler.transform(X_test), columns=X.columns)

# প্রসেস করা ডেটা সেভ করা
os.makedirs("datasets/nasa_data/processed", exist_ok=True)
X_train_scaled.to_csv("datasets/nasa_data/processed/X_train.csv", index=False)
X_test_scaled.to_csv("datasets/nasa_data/processed/X_test.csv", index=False)
y_train.to_csv("datasets/nasa_data/processed/y_train.csv", index=False)
y_test.to_csv("datasets/nasa_data/processed/y_test.csv", index=False)

print("\nSuccess! Processed data saved to datasets/nasa_data/processed/")
