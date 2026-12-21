# Guide d’exécution : Kafka + Flink (Kappa)

Commandes PowerShell, à lancer depuis la racine du projet. Prérequis : Docker Desktop et Python.

## 1. Préparer les données

Télécharger le [dataset UCI](https://archive.ics.uci.edu/dataset/235/individualhouseholdelectricpowerconsumption) et placer `household_power_consumption.txt` dans le dossier `data/`.

```powershell
py -m pip install -r requirements.txt
py producer\prepare_dataset.py
```

## 2. Démarrer Kafka et Flink

```powershell
# Une seule fois, uniquement si le réseau n'existe pas encore
if (-not (docker network ls -q --filter "name=^fichier_tp4_default$")) {
  docker network create fichier_tp4_default
}
# Connecteur Kafka pour Flink (non versionné dans Git)
mkdir -Force kappa\lib
Invoke-WebRequest -Uri "https://repo.maven.apache.org/maven2/org/apache/flink/flink-sql-connector-kafka/5.0.0-2.1/flink-sql-connector-kafka-5.0.0-2.1.jar" -OutFile "kappa\lib\flink-sql-connector-kafka-5.0.0-2.1.jar"

docker compose -f docker-compose.smartmeter.yml up -d
docker compose -f docker-compose.flink.yml up -d
```

- Flink : http://localhost:18083 (1 TaskManager, 4 slots)
- Kafka UI : http://localhost:8086

## 3. Créer les topics

```powershell
foreach ($t in "conso","alertes","alertes_rejeu") {
  docker exec kafka-smartmeter /opt/kafka/bin/kafka-topics.sh --bootstrap-server localhost:19093 --create --if-not-exists --topic $t --partitions 1 --replication-factor 1
}
```

## 4. Lancer les jobs (une seule fois)

La commande `sed` retire le caractère BOM au début des scripts, dans le conteneur.

```powershell
foreach ($f in "kappa_streaming.sql","kappa_replay.sql") {
  docker cp ".\kappa\sql\$f" "kappa-jobmanager:/tmp/$f"
  docker exec -u root kappa-jobmanager sed -i '1s/^\xEF\xBB\xBF//' "/tmp/$f"
  docker exec -it kappa-jobmanager ./bin/sql-client.sh -f "/tmp/$f"
}
```

Vérifier que 4 jobs sont `RUNNING`.

## 5. Envoyer les mesures (une seule fois)

```powershell
py producer\producer.py --limit 100 --delay 0.05
```

Relancer le producteur sur le même topic crée des doublons et fausse les résultats.

## 6. Résultats du test du 21/12/2026

| Topic | Contenu | Messages |
|---|---|---|
| `conso` | mesures envoyées | 100 |
| `alertes` | seuil 5 kW | 8 |
| `alertes_rejeu` | rejeu, seuil 6 kW | 5 |

## 7. Refaire un test propre

1. Annuler tous les jobs dans le tableau de bord Flink.
2. Supprimer les trois topics dans Kafka UI. Les messages sont alors effacés.
3. Reprendre à partir de l’étape 3.