"""Rejoue une journée dans un cluster isolé, sans toucher aux topics du groupe."""
import csv
import hashlib
import json
import subprocess
import time
import uuid
from datetime import datetime, timedelta
from pathlib import Path
from urllib.request import urlopen, urlretrieve

from confluent_kafka import Consumer, KafkaException, Producer, TopicPartition
from confluent_kafka.admin import AdminClient, NewTopic

from comparison.report import generate, compare

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OUT = ROOT / "results" / "comparaison"
DAY = datetime(2006, 12, 17)
BROKER = {"bootstrap.servers": "127.0.0.1:19095"}
GROUP = "comparaison-1h"
JAR = "flink-sql-connector-kafka-5.0.0-2.1.jar"


def connector():
    path = ROOT / "kappa" / "lib" / JAR
    path.parent.mkdir(exist_ok=True)
    if not path.is_file():
        urlretrieve("https://repo.maven.apache.org/maven2/org/apache/flink/"
                    "flink-sql-connector-kafka/5.0.0-2.1/" + JAR, path)
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if digest != "11cbbcd1163c4fae0d23f9e2c55b4ff57a719a39fe96fc780001cd21a4e5ba15":
        raise ValueError(f"Connecteur incomplet ou différent, vérifier {path}")


def wait_for(check, label, seconds=120):
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        try:
            if check():
                return
        except (OSError, KafkaException):
            pass
        time.sleep(1)
    raise TimeoutError(f"Délai dépassé pour {label}")


def flink(resource):
    with urlopen("http://127.0.0.1:18094/" + resource, timeout=3) as response:
        return json.load(response)


def replay(events):
    # Une seule partition, sans autre producteur. L'offset validé reflète
    # le dernier checkpoint réussi de Flink, pas sa position instantanée.
    probe = Consumer({**BROKER, "group.id": GROUP, "enable.auto.commit": False})
    reader = Consumer({**BROKER, "group.id": "lecture", "enable.auto.commit": False})
    reader.assign([TopicPartition("stats_horaires", 0, 0)])
    source = TopicPartition("conso", 0)
    producer = Producer({**BROKER, "enable.idempotence": True})
    failed, stats, triggers, samples = [], [], {}, []

    def delivery(error, message):
        if error:
            failed.append(str(error))

    def lag():
        high = probe.get_watermark_offsets(source, timeout=5)[1]
        offset = probe.committed([source], timeout=5)[0].offset
        pending = high - offset if offset >= 0 else None
        samples.append({"fin": high, "offset_valide": offset if offset >= 0 else None,
                        "lag": pending})
        return pending

    def receive(timeout):
        message = reader.poll(timeout)
        if message is None:
            return
        if message.error():
            raise KafkaException(message.error())
        now = time.perf_counter()
        result = json.loads(message.value())
        start = datetime.fromisoformat(result["window_start"])
        if start in triggers:
            result["latence_ms"] = round(1000 * (now - triggers[start]), 2)
        stats.append(result)

    try:
        # Préparer les connexions avant le chronométrage.
        producer.list_topics("conso", timeout=10)
        receive(0.5)
        began = time.perf_counter()
        for event in events:
            ts = datetime.fromisoformat(event["ts"])
            # À H:01 le watermark dépasse H:00 et clôt l'heure précédente.
            if ts.minute == 1 and ts >= DAY + timedelta(hours=1):
                triggers[ts.replace(minute=0) - timedelta(hours=1)] = time.perf_counter()
            producer.produce("conso", key=event["ts"], value=json.dumps(event), callback=delivery)
            producer.poll(0)
            receive(0)
            time.sleep(0.005)
        if producer.flush(20) or failed:
            raise RuntimeError(f"Envoi incomplet {failed}")
        duration = time.perf_counter() - began
        deadline = time.monotonic() + 60
        while len(stats) < 24 and time.monotonic() < deadline:
            receive(0.25)
        wait_for(lambda: lag() == 0, "validation des offsets Flink", 60)
        # Contrôler aussi les doublons déjà publiés.
        while reader.get_watermark_offsets(TopicPartition("stats_horaires", 0),
                                           timeout=5)[1] > len(stats):
            if time.monotonic() > deadline:
                raise TimeoutError("Lecture incomplète des résultats")
            receive(0.25)
        return stats, {"messages": len(events), "duree_envoi_s": round(duration, 4),
                       "messages_s": round(len(events) / duration, 2), "offsets": samples}
    finally:
        reader.close()
        probe.close()


def cluster(events):
    connector()
    cmd = ["docker", "compose", "-f", str(HERE / "compose.yml"),
           "-p", "hajar-" + uuid.uuid4().hex[:10]]

    def run(*args):
        subprocess.run([*cmd, *args], check=True)

    try:
        run("up", "-d")
        wait_for(lambda: flink("overview")["slots-available"] > 0, "Flink")
        admin = AdminClient(BROKER)
        wait_for(lambda: admin.list_topics(timeout=3).brokers, "Kafka")
        topics = [NewTopic(t, 1, 1) for t in ("conso", "stats_horaires")]
        for future in admin.create_topics(topics).values():
            future.result(timeout=20)
        run("exec", "-T", "jm", "./bin/sql-client.sh", "-f", "/opt/flink/hourly.sql")
        del admin
        wait_for(lambda: any(job["state"] == "RUNNING" and
                             job["tasks"]["running"] == job["tasks"]["total"]
                             for job in flink("jobs/overview")["jobs"]), "job horaire")
        # Laisser aux clients Kafka le temps de se connecter avant le rejeu.
        time.sleep(5)
        return replay(events)
    finally:
        run("down", "--volumes")


def main():
    from comparison.lakehouse import prepare, save_gold
    events = prepare(HERE / "uci_2006-12-17.txt", DAY)
    with (ROOT / "results/hourly_consumption.csv").open() as f:
        batch = [row for row in csv.DictReader(f) if row["hour"].startswith(str(DAY.date()))]
    stats, metrics = cluster(events)
    rows = compare(batch, stats, DAY)
    save_gold(rows)
    generate(OUT, rows, stats, metrics)
    print(OUT / "dashboard.html")
    if any(row["statut"] != "OK" for row in rows):
        raise SystemExit("Écarts détectés, consulter le tableau horaire.")


if __name__ == "__main__":
    main()
