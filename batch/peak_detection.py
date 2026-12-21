
import csv
import argparse
from pathlib import Path

# Dossier du projet
BASE_DIR = Path(__file__).resolve().parent.parent

# Fichier contenant les statistiques horaires
INPUT_FILE = BASE_DIR / "results" / "hourly_consumption.csv"

# Fichier de sortie
OUTPUT_FILE = BASE_DIR / "results" / "consumption_peaks.csv"


def detect_peaks(threshold):
    if not INPUT_FILE.exists():
        print(f"Erreur : fichier introuvable : {INPUT_FILE}")
        return

    peaks = []
    total_hours = 0

    print("Lecture des statistiques horaires...")

    with open(INPUT_FILE, "r", encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)

        for row in reader:
            total_hours += 1

            maximum = float(row["maximum_power_kw"])

            # Un pic est détecté si la puissance maximale
            # de l'heure atteint ou dépasse le seuil.
            if maximum >= threshold:
                peaks.append({
                    "hour": row["hour"],
                    "average_power_kw": row["average_power_kw"],
                    "maximum_power_kw": row["maximum_power_kw"],
                    "measurement_count": row["measurement_count"],
                    "threshold_kw": threshold
                })

    # Enregistrer les pics détectés
    with open(OUTPUT_FILE, "w", encoding="utf-8", newline="") as file:
        fieldnames = [
            "hour",
            "average_power_kw",
            "maximum_power_kw",
            "measurement_count",
            "threshold_kw"
        ]

        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(peaks)

    print("\n========== PEAK DETECTION TERMINEE ==========")
    print(f"Seuil utilisé : {threshold} kW")
    print(f"Nombre d'heures analysées : {total_hours}")
    print(f"Nombre de pics détectés : {len(peaks)}")
    print(f"Résultat : {OUTPUT_FILE}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Détection des pics de consommation électrique"
    )

    parser.add_argument(
        "--threshold",
        type=float,
        default=5.0,
        help="Seuil de détection en kW (par défaut : 5)"
    )

    args = parser.parse_args()

    if args.threshold < 0:
        parser.error("Le seuil doit être positif ou nul.")

    detect_peaks(args.threshold)
