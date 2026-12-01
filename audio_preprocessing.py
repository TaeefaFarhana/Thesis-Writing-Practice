import os
import numpy as np
import pandas as pd
from scipy.fft import rfft, rfftfreq
from scipy.io.wavfile import write

print("Sound Agent: Audio Dataset তৈরি ও Feature Extraction শুরু হচ্ছে...")

# প্যারামিটার সেটআপ
sample_rate = 16000  # 16 kHz
duration = 1.0  # 1 সেকেন্ডের অডিও ক্লিপ
t = np.linspace(0, duration, int(sample_rate * duration), endpoint=False)

os.makedirs("datasets/audio_data/raw_wav", exist_ok=True)
os.makedirs("datasets/audio_data/processed", exist_ok=True)

np.random.seed(42)
records = []

# ৩টি ক্লাস: 0 = Low Freq (150 Hz), 1 = Mid Freq (600 Hz), 2 = High Freq Anomaly (1500 Hz)
classes = {
    0: {"name": "low_rumble", "freq": 150},
    1: {"name": "mid_alert", "freq": 600},
    2: {"name": "high_anomaly", "freq": 1500},
}

samples_per_class = 50  # প্রতি ক্লাসে ৫০টি করে মোট ১৫০টি অডিও

for label, info in classes.items():
    for i in range(samples_per_class):
        # মূল সিগন্যাল + সামান্য ফ্রিকোয়েন্সি ভ্যারিয়েশন
        freq = info["freq"] + np.random.uniform(-20, 20)
        clean_signal = 0.6 * np.sin(2 * np.pi * freq * t)

        # বাস্তবসম্মত Random Noise যোগ করা (Adaptive Filtering পরীক্ষার জন্য জরুরি)
        noise_level = np.random.uniform(0.1, 0.5)
        noise = noise_level * np.random.normal(0, 1, len(t))
        noisy_signal = clean_signal + noise

        # প্রথম ৩টি স্যাম্পল WAV ফাইল হিসেবে সেভ করা (শোনার বা প্রমাণের জন্য)
        if i < 3:
            wav_filename = (
                f"datasets/audio_data/raw_wav/{info['name']}_{i}.wav"
            )
            write(wav_filename, sample_rate, np.int16(noisy_signal * 32767))

        # অডিও থেকে গুরুত্বপূর্ণ ফিচার (Time & Frequency Domain) বের করা
        rms_energy = np.sqrt(np.mean(noisy_signal**2))
        zero_crossing_rate = np.mean(
            np.abs(np.diff(np.sign(noisy_signal)))
        ) / 2
        peak_amplitude = np.max(np.abs(noisy_signal))

        # FFT (Fast Fourier Transform) দিয়ে Dominant Frequency বের করা
        fft_vals = np.abs(rfft(noisy_signal))
        fft_freqs = rfftfreq(len(noisy_signal), 1 / sample_rate)
        dominant_freq = fft_freqs[np.argmax(fft_vals)]
        spectral_centroid = np.sum(fft_freqs * fft_vals) / np.sum(fft_vals)

        records.append({
            "rms_energy": rms_energy,
            "zero_crossing_rate": zero_crossing_rate,
            "peak_amplitude": peak_amplitude,
            "dominant_freq": dominant_freq,
            "spectral_centroid": spectral_centroid,
            "noise_level": noise_level,
            "label": label,
        })

df_audio = pd.DataFrame(records)
output_csv = "datasets/audio_data/processed/audio_features.csv"
df_audio.to_csv(output_csv, index=False)

print(
    f"\nSuccess! মোট {len(df_audio)}টি অডিও স্যাম্পল তৈরি ও ফিচার সেভ হয়েছে: '{output_csv}'"
)
print("Sample WAV files saved in: datasets/audio_data/raw_wav/")
print("\nপ্রথম ৫টি অডিও ফিচারের নমুনা:")
print(df_audio.head())
