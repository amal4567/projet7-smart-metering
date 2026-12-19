# Architecture Lambda — Smart Metering

## 1. Introduction

L'architecture Lambda est une architecture Big Data qui combine deux chemins de traitement :

- Batch Layer : traitement des données historiques.
- Speed Layer : traitement des données en temps réel.
- Serving Layer : mise à disposition des résultats.

Dans notre projet, cette architecture est appliquée à l'analyse de la consommation électrique.

## 2. Batch Layer

La Batch Layer traite l'ensemble des données historiques provenant du dataset UCI.

Les opérations réalisées sont :

- Nettoyage des données.
- Suppression des valeurs manquantes.
- Création d'un timestamp.
- Calcul des moyennes horaires.
- Calcul des moyennes journalières.
- Détection des pics de consommation.
- Génération des graphiques.

### Scripts utilisés

- producer/prepare_dataset.py
- batch/batch_analysis.py
- batch/peak_detection.py
- batch/visualize_results.py

### Résultats

- results/hourly_consumption.csv
- results/daily_consumption.csv
- results/consumption_peaks.csv
- results/hourly_consumption.png
- results/daily_consumption.png
- results/consumption_peaks.png

Le traitement Batch a été exécuté sur 2 049 280 mesures nettoyées.

Il a produit :
- 34 168 périodes horaires.
- 1 433 périodes journalières.
- 2 373 heures de pic avec un seuil de 5 kW.

Remarque : la détection actuelle identifie les heures dont la puissance maximale atteint ou dépasse le seuil.

## 3. Speed Layer

La Speed Layer permet de traiter les nouvelles mesures dès leur arrivée.

Dans notre projet :

1. Le producteur Python lit le dataset nettoyé.
2. Les mesures sont envoyées dans Apache Kafka.
3. Le topic principal est `conso`.
4. Le moteur Streaming (Flink ou Spark Structured Streaming) consomme les événements.
5. Les moyennes sont calculées sur des fenêtres temporelles.
6. Les pics détectés sont envoyés dans le topic `alertes`.

Le champ `ts` représente l'heure réelle de la mesure. Il doit être utilisé comme Event Time.

État : Kafka et le producteur ont été testés. Le traitement Streaming et la publication effective des alertes doivent encore être intégrés et validés avec le travail de Salma.

## 4. Serving Layer

La Serving Layer permet de consulter les résultats issus des deux chemins de traitement.

Elle doit réunir :

- Les résultats historiques de la Batch Layer.
- Les résultats récents de la Speed Layer.
- Les alertes de consommation.

Les résultats pourront être présentés sous forme de fichiers, de tableaux ou d'un tableau de bord.

État : la conception est définie, mais l'intégration effective des résultats Batch et Streaming reste à finaliser.

## 5. Schéma de fonctionnement

```text
Dataset UCI
     |
     v
Nettoyage des données
     |
     +----------------------+
     |                      |
     v                      v
 Batch Layer           Producteur Python
     |                      |
     v                      v
Moyennes et pics       Kafka: conso
                            |
                            v
                       Speed Layer
                            |
                            v
                      Kafka: alertes
     |                      |
     +----------+-----------+
                |
                v
          Serving Layer
                |
                v
       Consultation des résultats
       ## 6. Avantages et limites

### Avantages

- Traitement des données historiques et des données en temps réel.
- Possibilité de recalculer les résultats historiques.
- Détection rapide des pics de consommation.
- Adaptation aux grands volumes de données.

### Limites

- Complexité de maintenance de deux chemins de traitement.
- Duplication possible de la logique métier.
- Synchronisation nécessaire entre Batch et Streaming.
- Coût d'exploitation plus élevé.

## 7. Conclusion

L'architecture Lambda permet de combiner le traitement historique et le traitement en temps réel.

Dans notre projet, la Batch Layer est réalisée avec Python et la Speed Layer est prévue avec Kafka et un moteur Streaming.

La Serving Layer permettra de consulter les résultats consolidés des deux traitements.