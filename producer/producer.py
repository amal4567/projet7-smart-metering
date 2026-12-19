
import csv
import json
import time
import argparse
from pathlib import Path
from confluent_kafka import Producer

PROJECT_DIR = Path(__file__).resolve().parent.parent
DATASET_FILE = PROJECT_DIR / "data" / "cleaned_dataset.csv"

KAFKA_CONFIG = {
    "bootstrap.servers": "localhost:9093",
    "client.id": "smart-meter-producer"
}

TOPIC = "conso"

sent = 0
delivered = 0
errors = 0


def get_value(row, *possible_names):
    for name in possible_names:
        if name in row and row[name] not in (None, ""):
            return row[name]
    raise ValueError(f"Colonne introuvable : {possible_names}")


def delivery_report(error, message):
    global delivered, errors

    if error is not None:
        errors += 1
        print(f"Erreur d'envoi : {error}")
    else:
        delivered += 1


def main():
    global sent

    parser = argparse.ArgumentParser(
        description="Producer Kafka pour Smart Metering"
    )

    parser.add_argument("--delay", type=float, default=0.05)
    parser.add_argument("--limit", type=int, default=0)

    args = parser.parse_args()

    if not DATASET_FILE.exists():
        raise FileNotFoundError(
            f"Dataset introuvable : {DATASET_FILE}"
        )

    producer = Producer(KAFKA_CONFIG)

    print(f"Dataset : {DATASET_FILE}")
    print(f"Kafka : {KAFKA_CONFIG['bootstrap.servers']}")
    print(f"Topic : {TOPIC}")
    print("Démarrage du Producer...\n")

    with open(DATASET_FILE, "r", encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)

        for row in reader:
            try:
                event = {
                    "ts": get_value(row, "ts", "timestamp"),
                    "puissance_kw": float(get_value(
                        row, "puissance_kw", "Global_active_power"
                    )),
                    "tension": float(get_value(
                        row, "tension", "Voltage"
                    )),
                    "intensite": float(get_value(
                        row, "intensite", "Global_intensity"
                    ))
                }

                message = json.dumps(event, ensure_ascii=False)

                producer.produce(
                    TOPIC,
                    key=event["ts"],
                    value=message,
                    callback=delivery_report
                )

                producer.poll(0)
                sent += 1

                if sent % 1000 == 0:
                    print(f"{sent} messages traités...")

                if args.delay > 0:
                    time.sleep(args.delay)

                if args.limit > 0 and sent >= args.limit:
                    break

            except (ValueError, KeyError) as error:
                print(f"Ligne ignorée : {error}")

    remaining = producer.flush(timeout=30)

    print("\n========== PRODUCER TERMINE ==========")
    print(f"Messages traités : {sent}")
    print(f"Messages livrés : {delivered}")
    print(f"Erreurs d'envoi : {errors}")
    print(f"Messages en attente : {remaining}")
    print(f"Topic : {TOPIC}")
    print("=======================================")


if __name__ == "__main__":
    main()
