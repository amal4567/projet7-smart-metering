"""Comparaison par heure. La référence d'Amal est arrondie à 4 décimales."""
import csv
import json
import math
import statistics
from collections import defaultdict
from datetime import datetime, timedelta

THRESHOLD = 5.0
TOLERANCE = 0.00005 + 1e-12


def compare(batch, stream, day):
    left, right = defaultdict(list), defaultdict(list)
    for item in batch:
        left[datetime.fromisoformat(item["hour"])].append(item)
    for item in stream:
        start = datetime.fromisoformat(item["window_start"].replace("T", " "))
        if datetime.fromisoformat(item["window_end"]) != start + timedelta(hours=1):
            raise ValueError("Durée de fenêtre invalide")
        right[start].append(item)
    hours = [day + timedelta(hours=h) for h in range(24)]
    if (left.keys() | right.keys()) - set(hours):
        raise ValueError("Fenêtre décalée ou hors de la journée étudiée")
    results = []
    for hour in hours:
        a, b = left[hour], right[hour]
        x, y = a[0] if len(a) == 1 else {}, b[0] if len(b) == 1 else {}
        avg = float(x["average_power_kw"]) if x else None
        peak = float(x["maximum_power_kw"]) if x else None
        n = int(x["measurement_count"]) if x else None
        gap = abs(avg - y["moyenne_kw"]) if x and y else None
        if max(len(a), len(b)) > 1:
            status = "Doublon"
        elif not x or not y:
            status = "Batch absent" if not x else "Flink absent"
        elif n != y["nombre_mesures"] or n != 60:
            status = "Effectif incorrect"
        elif not all(map(math.isfinite, (avg, peak, y["moyenne_kw"], y["maximum_kw"]))):
            status = "Valeur invalide"
            gap = None
        elif gap > TOLERANCE or abs(peak - y["maximum_kw"]) > TOLERANCE:
            status = "Écart"
        elif (peak >= THRESHOLD) != (y["maximum_kw"] >= THRESHOLD):
            status = "Pic différent"
        else:
            status = "OK"
        results.append(dict(heure=str(hour), batch_kw=avg, flink_kw=y.get("moyenne_kw"),
                            ecart_kw=round(gap, 10) if gap is not None else None,
                            n_batch=n, n_flink=y.get("nombre_mesures"), max_batch_kw=peak,
                            max_flink_kw=y.get("maximum_kw"),
                            pic=peak >= THRESHOLD if x else None,
                            latence_ms=y.get("latence_ms"), statut=status))
    return results


def generate(out, rows, stats, metrics):
    from comparison.dashboard import render
    out.mkdir(parents=True, exist_ok=True)
    times = [r["latence_ms"] for r in rows if r["latence_ms"] is not None]
    metrics["latence_mediane_ms"] = round(statistics.median(times), 2) if times else None
    metrics["heures_conformes"] = sum(r["statut"] == "OK" for r in rows)
    metrics["heures_pic"] = sum(r["pic"] is True for r in rows)
    metrics["ecart_max_kw"] = max((r["ecart_kw"] for r in rows if r["ecart_kw"] is not None),
                                 default=None)
    with (out / "comparaison.csv").open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    for name, obj in [("flink", stats), ("mesures", metrics)]:
        (out / (name + ".json")).write_text(json.dumps(obj, indent=2), encoding="utf-8")
    render(out, rows, metrics)
