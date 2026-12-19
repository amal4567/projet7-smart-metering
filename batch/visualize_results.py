
import csv
from pathlib import Path
import matplotlib

# Backend مناسب لإنشاء الصور دون فتح نافذة رسومية
matplotlib.use("Agg")

import matplotlib.pyplot as plt

BASE_DIR = Path(__file__).resolve().parent.parent
RESULTS_DIR = BASE_DIR / "results"


def read_csv(filename):
    with open(RESULTS_DIR / filename, "r", encoding="utf-8") as file:
        return list(csv.DictReader(file))


# 1. Consommation horaire
hourly = read_csv("hourly_consumption.csv")

hours = [row["hour"] for row in hourly]
hourly_avg = [float(row["average_power_kw"]) for row in hourly]

plt.figure(figsize=(12, 5))
plt.plot(hourly_avg, linewidth=0.5)
plt.title("Consommation moyenne par heure")
plt.xlabel("Index des heures")
plt.ylabel("Puissance moyenne (kW)")
plt.savefig(RESULTS_DIR / "hourly_consumption.png", dpi=100)
plt.close()


# 2. Consommation journalière
daily = read_csv("daily_consumption.csv")

dates = [row["date"] for row in daily]
daily_avg = [float(row["average_power_kw"]) for row in daily]

plt.figure(figsize=(12, 5))
plt.plot(daily_avg, marker=".", markersize=2)
plt.title("Consommation moyenne par jour")
plt.xlabel("Index des jours")
plt.ylabel("Puissance moyenne (kW)")
plt.savefig(RESULTS_DIR / "daily_consumption.png", dpi=100)
plt.close()


# 3. Détection des pics
peaks = read_csv("consumption_peaks.csv")

peak_values = [float(row["maximum_power_kw"]) for row in peaks]

plt.figure(figsize=(12, 5))
plt.plot(peak_values, marker=".", linestyle="none")
plt.axhline(y=5, linestyle="--", label="Seuil de 5 kW")
plt.title("Pics de consommation détectés")
plt.xlabel("Index des pics")
plt.ylabel("Puissance maximale (kW)")
plt.legend()
plt.savefig(RESULTS_DIR / "consumption_peaks.png", dpi=100)
plt.close()

print("========== VISUALISATION TERMINEE ==========")
print("3 graphiques créés dans results/")
