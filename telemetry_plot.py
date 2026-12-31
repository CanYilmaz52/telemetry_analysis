import pandas as pd
import matplotlib.pyplot as plt

df = pd.read_csv("telemetry_results.csv")

plt.figure()

plt.bar(df["message"], df["frequency_hz"])

plt.xticks(rotation=60)

plt.xlabel("MAVLink Message Type")
plt.ylabel("Frequency (Hz)")
plt.title("Telemetry Message Frequency Analysis")

plt.tight_layout()

plt.show()