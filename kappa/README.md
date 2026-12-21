# Kappa Architecture - Smart Metering

## 1. Overview

This folder contains the Kappa streaming implementation for the Smart Metering project.

The solution uses Apache Kafka to receive electricity consumption measurements and Apache Flink SQL to process them in real time.

The Kappa implementation is maintained separately from the Lambda batch implementation.

## 2. Architecture

```text
Electricity Dataset
        |
        v
   Kafka Producer
        |
        v
 Kafka topic: conso
        |
        v
 Apache Flink SQL
        |
        +----------------------+
        |                      |
        v                      v
  5-minute windows       1-hour windows
        |                      |
        +----------+-----------+
                   |
                   v
          Peak detection
          maximum_kw >= 5.0
                   |
                   v
          Kafka topic: alertes
```

## 3. Technologies

- Apache Kafka 3.9.1
- Apache Flink 2.1.0
- Flink SQL
- Kafka SQL Connector 5.0.0 for Flink 2.1
- Docker


## 4. Kafka configuration

| Parameter | Value |
|---|---|
| Kafka container | kafka-smartmeter |
| Internal bootstrap server | kafka-smartmeter:19093 |
| External bootstrap server | localhost:9093 |
| Input topic | conso |
| Original alerts topic | alertes |
| Replay alerts topic | alertes_rejeu |

Flink containers must be connected to a Docker network that provides access to the Kafka broker.

## 5. Input event format

Each Kafka message contains a JSON measurement:

```json
{
  "ts": "2006-12-16 17:24:00",
  "puissance_kw": 4.216,
  "tension": 234.84,
  "intensite": 18.4
}
```

## 6. Original Kappa streaming - 5 kW

SQL file: sql/kappa_streaming.sql

Two independent Kafka source tables are used:
- conso_source: 5-minute processing.
- conso_source_1h: 1-hour processing.

The processing calculates:
- Average power using AVG(puissance_kw).
- Maximum power using MAX(puissance_kw).
- Number of measurements using COUNT(*).

A peak alert is generated when:

```sql
maximum_kw >= 5.0
```

Results are published to Kafka topic alertes.

## 7. Kappa replay - 6 kW

SQL file: sql/kappa_replay.sql

The replay demonstrates Kappa reprocessing.

The same Kafka input topic conso is read again from the earliest offset.

New consumer group IDs are used to replay historical messages independently.

The detection threshold is changed from 5 kW to 6 kW:

```sql
maximum_kw >= 6.0
```

Replay results are published to the separate Kafka topic alertes_rejeu.

This allows comparison between the original processing and replay results.

## 8. Flink environment

Flink JobManager dashboard:

http://localhost:18083

Start the Flink SQL Client from PowerShell:

```powershell
docker exec -it kappa-jobmanager ./bin/sql-client.sh
```

Required Kafka SQL connector:

flink-sql-connector-kafka-5.0.0-2.1.jar

The connector JAR must be available in the lib directory of the JobManager and TaskManager containers.

## 9. Running the SQL scripts

Start Kafka and Flink services and verify network connectivity between Flink and Kafka.

Copy the SQL scripts into the JobManager container:

```powershell
docker cp .\kappa\sql\kappa_streaming.sql kappa-jobmanager:/tmp/kappa_streaming.sql
docker cp .\kappa\sql\kappa_replay.sql kappa-jobmanager:/tmp/kappa_replay.sql
```

Open the Flink SQL Client:

```powershell
docker exec -it kappa-jobmanager ./bin/sql-client.sh
```

Run the original streaming script:

```sql
SOURCE '/tmp/kappa_streaming.sql';
```

Run the replay script in a separate SQL Client session:

```sql
SOURCE '/tmp/kappa_replay.sql';
```

The INSERT statements create continuous streaming jobs. Their status can be checked in the Flink dashboard.

## 10. Validation and results

The Kappa implementation was tested with Kafka and Flink.

### Original processing - threshold 5 kW

- Input topic: conso
- Output topic: alertes
- Window sizes: 5 minutes and 1 hour
- Peak detection condition: maximum_kw >= 5.0
- Observed output during the test: 15 alert messages

### Replay processing - threshold 6 kW

- Input topic: conso, replayed from the earliest offset
- Output topic: alertes_rejeu
- Window sizes: 5 minutes and 1 hour
- Peak detection condition: maximum_kw >= 6.0
- Observed output during the test: 8 alert messages

All observed replay alerts had seuil_kw = 6.0 and maximum_kw >= 6.0.

Both 5-minute and 1-hour replay windows produced alert messages.

These results demonstrate Kafka replay and reprocessing with a modified threshold.

## 11. Project structure

```text
kappa/
|-- README.md
`-- sql/
    |-- kappa_streaming.sql
    `-- kappa_replay.sql
```

The kappa directory contains only the SQL scripts and documentation for the Kappa implementation.
