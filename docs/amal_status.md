# Avancement de la partie Amal

## Travaux réalisés

- Configuration de Docker.
- Configuration d'Apache Kafka.
- Installation de Kafka UI.
- Création des topics conso et alertes.
- Nettoyage du dataset UCI.
- Développement du producteur Python.
- Envoi de messages dans Kafka.
- Calcul des moyennes horaires et journalières.
- Détection des pics de consommation.
- Génération des graphiques Batch.

## Résultats

- Dataset initial : 2 075 259 lignes.
- Valeurs manquantes supprimées : 25 979.
- Dataset nettoyé : 2 049 280 lignes.
- Périodes horaires : 34 168.
- Périodes journalières : 1 433.
- Heures de pic détectées : 2 373 avec un seuil de 5 kW.

## Travail restant

- Intégration du traitement Streaming de Salma.
- Validation de la publication des alertes dans Kafka.
- Finalisation de la Serving Layer.
- Comparaison des résultats Batch et Streaming.