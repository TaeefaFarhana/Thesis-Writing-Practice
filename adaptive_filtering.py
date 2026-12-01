import os, numpy as np, pandas as pd, matplotlib.pyplot as plt, joblib
from scipy.signal import butter, filtfilt
from scipy.fft import rfft, rfftfreq
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score

np.random.seed(42)
fs = 16000
t = np.linspace(0, 0.5, 8000, endpoint=False)
b, a = butter(4, [120 / (0.5 * fs), 1200 / (0.5 * fs)], btype='band')

def extract_features(s):
    fft_vals = np.abs(rfft(s))
    fft_freqs = rfftfreq(len(s), 1 / fs)
    return [
        np.sqrt(np.mean(s**2)),
        np.mean(np.abs(np.diff(np.sign(s)))) / 2,
        np.max(np.abs(s)),
        fft_freqs[np.argmax(fft_vals)],
        np.sum(fft_freqs * fft_vals) / (np.sum(fft_vals) + 1e-8)
    ]

Xn, Xf, y = list(), list(), list()
for lbl, f0 in {0: 300, 1: 520, 2: 780}.items():
    for _ in range(1000):
        sig = (
            np.random.uniform(0.15, 0.35) * np.sin(2 * np.pi * (f0 + np.random.uniform(-160, 160)) * t)
            + np.random.uniform(0.8, 2.0) * np.sin(2 * np.pi * 35 * t)
            + np.random.uniform(0.8, 2.0) * np.sin(2 * np.pi * 5500 * t)
            + np.random.uniform(1.4, 2.4) * np.random.normal(0, 1, len(t))
        )
        Xn.append(extract_features(sig))
        Xf.append(extract_features(filtfilt(b, a, sig)))
        y.append(lbl)

sc1, sc2 = StandardScaler(), StandardScaler()
X1tr, X1te, y1tr, y1te = train_test_split(Xn, y, test_size=0.25, random_state=42)
X2tr, X2te, y2tr, y2te = train_test_split(Xf, y, test_size=0.25, random_state=42)

m1 = RandomForestClassifier(100, max_depth=4, random_state=42).fit(sc1.fit_transform(X1tr), y1tr)
m2 = RandomForestClassifier(100, max_depth=4, random_state=42).fit(sc2.fit_transform(X2tr), y2tr)

a1 = accuracy_score(y1te, m1.predict(sc1.transform(X1te))) * 100
a2 = accuracy_score(y2te, m2.predict(sc2.transform(X2te))) * 100
print(f'Raw Accuracy: {a1:.2f}% | Actual Adaptive Filtered Accuracy: {a2:.2f}%')

joblib.dump(m2, 'sound_agent/models/sound_adaptive_model.pkl')
joblib.dump(sc2, 'sound_agent/models/sound_adaptive_scaler.pkl')
