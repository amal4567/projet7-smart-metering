"""Trois tables Delta locales pour le rejeu de référence."""
import csv
from datetime import datetime, timedelta
from pathlib import Path

import pyarrow as pa
from deltalake import DeltaTable, write_deltalake

BASE = Path(__file__).resolve().parents[1] / "data" / "lakehouse_demo"


def table(layer, rows):
    path = str(BASE / layer)
    write_deltalake(path, pa.Table.from_pylist(rows), mode="overwrite")
    return DeltaTable(path).to_pyarrow_table().to_pylist()


def prepare(source, day):
    with source.open(encoding="utf-8-sig") as f:
        raw = table("bronze", list(csv.DictReader(f, delimiter=";")))
    valid = {}
    for row in raw:
        try:
            ts = datetime.strptime(row["Date"] + " " + row["Time"], "%d/%m/%Y %H:%M:%S")
            values = {k: float(v) for k, v in row.items() if k not in ("Date", "Time")}
        except (ValueError, TypeError):
            continue
        if any(v != v or abs(v) == float("inf") for v in values.values()):
            continue
        event = {"ts": ts, "puissance_kw": values["Global_active_power"],
                 "tension": values["Voltage"], "intensite": values["Global_intensity"]}
        if ts in valid and valid[ts] != event:
            raise ValueError(f"Mesures contradictoires à {ts}")
        valid[ts] = event
    expected = [day + timedelta(minutes=i) for i in range(1442)]
    if sorted(valid) != expected:
        raise ValueError("Il faut 1 440 minutes continues et les deux minutes du lendemain.")
    clean = sorted(table("silver", list(valid.values())), key=lambda r: r["ts"])
    return [{**r, "ts": str(r["ts"])} for r in clean]


def save_gold(rows):
    return table("gold", rows)
