
import csv
from pathlib import Path
from datetime import datetime
from collections import defaultdict

PROJECT_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = PROJECT_DIR / "data" / "cleaned_dataset.csv"
RESULTS_DIR = PROJECT_DIR / "results"

HOURLY_OUTPUT = RESULTS_DIR / "hourly_consumption.csv"
DAILY_OUTPUT = RESULTS_DIR / "daily_consumption.csv"


def aggregate_data():
    hourly = defaultdict(lambda: {
        "total": 0.0,
        "count": 0,
        "maximum": 0.0
    })

    daily = defaultdict(lambda: {
        "total": 0.0,
        "count": 0,
        "maximum": 0.0
    })

    total_rows = 0

    print("Lecture du dataset...")

    with open(INPUT_FILE, "r", encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)

        for row in reader:
            timestamp = row.get("timestamp") or row.get("ts")

            power = row.get("Global_active_power") or row.get("puissance_kw")

            if not timestamp or not power:
                continue

            try:
                date_time = datetime.strptime(
                    timestamp, "%Y-%m-%d %H:%M:%S"
                )
                power = float(power)

                hour_key = date_time.strftime("%Y-%m-%d %H:00:00")
                day_key = date_time.strftime("%Y-%m-%d")

                for groups, key in (
                    (hourly, hour_key),
                    (daily, day_key)
                ):
                    groups[key]["total"] += power
                    groups[key]["count"] += 1
                    groups[key]["maximum"] = max(
                        groups[key]["maximum"], power
                    )

                total_rows += 1

                if total_rows % 500000 == 0:
                    print(f"{total_rows} lignes traitées...")

            except (ValueError, TypeError):
                continue

    return hourly, daily, total_rows


def save_results(data, output_file, period_name):
    with open(output_file, "w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)

        writer.writerow([
            period_name,
            "average_power_kw",
            "maximum_power_kw",
            "measurement_count"
        ])

        for period in sorted(data):
            values = data[period]

            average = values["total"] / values["count"]

            writer.writerow([
                period,
                round(average, 4),
                round(values["maximum"], 4),
                values["count"]
            ])


def main():
    if not INPUT_FILE.exists():
        raise FileNotFoundError(f"Dataset introuvable : {INPUT_FILE}")

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    hourly, daily, total_rows = aggregate_data()

    save_results(hourly, HOURLY_OUTPUT, "hour")
    save_results(daily, DAILY_OUTPUT, "date")

    print("\n========== BATCH TERMINE ==========")
    print(f"Lignes traitées : {total_rows}")
    print(f"Nombre de périodes horaires : {len(hourly)}")
    print(f"Nombre de jours : {len(daily)}")
    print(f"Résultat horaire : {HOURLY_OUTPUT}")
    print(f"Résultat journalier : {DAILY_OUTPUT}")
    print("===================================")


if __name__ == "__main__":
    main()
