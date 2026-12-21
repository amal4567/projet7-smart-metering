
import csv
from datetime import datetime
from pathlib import Path

# Chemins du projet
PROJECT_DIR = Path(__file__).resolve().parent.parent
INPUT_FILE = PROJECT_DIR / "data" / "household_power_consumption.txt"
OUTPUT_FILE = PROJECT_DIR / "data" / "cleaned_dataset.csv"

NUMERIC_COLUMNS = [
    "Global_active_power",
    "Global_reactive_power",
    "Voltage",
    "Global_intensity",
    "Sub_metering_1",
    "Sub_metering_2",
    "Sub_metering_3",
]

OUTPUT_COLUMNS = ["timestamp"] + NUMERIC_COLUMNS


def main():
    if not INPUT_FILE.exists():
        raise FileNotFoundError(f"Dataset introuvable : {INPUT_FILE}")

    total_rows = 0
    valid_rows = 0
    missing_rows = 0
    duplicate_rows = 0
    invalid_rows = 0

    previous_timestamp = None

    with open(INPUT_FILE, "r", encoding="utf-8-sig", newline="") as source, \
         open(OUTPUT_FILE, "w", encoding="utf-8", newline="") as destination:

        reader = csv.DictReader(source, delimiter=";")
        writer = csv.DictWriter(
            destination,
            fieldnames=OUTPUT_COLUMNS
        )
        writer.writeheader()

        for row in reader:
            total_rows += 1

            try:
                # Fusionner Date et Time
                timestamp = datetime.strptime(
                    row["Date"].strip() + " " + row["Time"].strip(),
                    "%d/%m/%Y %H:%M:%S"
                )

                # Vérifier les valeurs numériques
                values = {}

                for column in NUMERIC_COLUMNS:
                    value = row[column].strip()

                    if value == "" or value == "?":
                        raise ValueError("Valeur manquante")

                    number = float(value)

                    if not (number == number):  # Vérifier NaN
                        raise ValueError("Valeur NaN")

                    values[column] = value

            except ValueError as error:
                if str(error) in ("Valeur manquante", "Valeur NaN"):
                    missing_rows += 1
                else:
                    invalid_rows += 1
                continue

            except (KeyError, TypeError):
                invalid_rows += 1
                continue

            # Le dataset original est chronologique :
            # vérifier les doublons consécutifs
            if timestamp == previous_timestamp:
                duplicate_rows += 1
                continue

            previous_timestamp = timestamp

            output_row = {
                "timestamp": timestamp.strftime("%Y-%m-%d %H:%M:%S")
            }
            output_row.update(values)

            writer.writerow(output_row)
            valid_rows += 1

    print("\n========== NETTOYAGE TERMINE ==========")
    print(f"Lignes originales       : {total_rows}")
    print(f"Lignes valides conservees: {valid_rows}")
    print(f"Lignes avec valeurs manquantes: {missing_rows}")
    print(f"Lignes dupliquees       : {duplicate_rows}")
    print(f"Lignes invalides        : {invalid_rows}")
    print(f"\nFichier nettoye : {OUTPUT_FILE}")
    print("========================================")


if __name__ == "__main__":
    main()
