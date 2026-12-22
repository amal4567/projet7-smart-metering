 
# Projet 7 — Analyse de la consommation électrique : Compteurs électriques intelligents

**Démonstration de Hajar.** [Tableau horaire](results/comparaison/comparaison.csv),
[résultats et analyse](docs/rapport_hajar.md) et [guide de la comparaison](comparison/README.md).
La [présentation](docs/Hajar-Projet-7.pptx) et la [fiche de préparation à l’oral](docs/oral_hajar.md) accompagnent la démonstration.
Pour ouvrir les graphiques sans Docker, ouvrir `results/comparaison/dashboard.html` dans le navigateur.
Pour relancer la comparaison sous Windows, démarrer Docker Desktop et lancer
`py -m comparison.start` depuis la racine.

## 1. Présentation du projet

**Module :** Traitement des données en temps réel  
**Formation :** Master Big Data — 2026–2027  
**Encadrement :** Pr. Hafsa Ouchra

### Membres du groupe

- **Amal** — Fondations, préparation des données et architecture Lambda
- **Salma** — Architecture Kappa et traitement Streaming
- **Hajar** — Lakehouse, comparaison des architectures et synthèse

---

## 2. Contexte et problématique

Les compteurs électriques intelligents permettent de collecter régulièrement des mesures liées à la consommation électrique.

L'analyse de ces données permet notamment de suivre la consommation, de calculer des moyennes périodiques et de détecter les pics de consommation.

La problématique de ce projet est la suivante :

**Comment traiter et analyser efficacement les données de consommation électrique en temps réel, détecter les pics de consommation et comparer différentes architectures Big Data ?**

Pour répondre à cette problématique, nous étudions et mettons en pratique trois approches :

- Architecture Lambda
- Architecture Kappa
- Architecture Lakehouse

---

## 3. Objectifs du projet

Les principaux objectifs sont :

- Comprendre les architectures Lambda, Kappa et Lakehouse.
- Préparer et nettoyer un dataset réel de consommation électrique.
- Simuler l'arrivée des mesures électriques en temps réel.
- Utiliser Apache Kafka pour transmettre les événements.
- Calculer les moyennes de consommation par période.
- Détecter les pics de consommation électrique.
- Comparer les résultats du traitement Batch et Streaming.
- Étudier les performances : latence, débit et retard de traitement.

---

## 4. Dataset utilisé

**Nom :** Individual Household Electric Power Consumption

**Source :** UCI Machine Learning Repository

Lien : https://archive.ics.uci.edu/dataset/235/individualhouseholdelectricpowerconsumption

### Description

Le dataset contient environ 2 millions de mesures électriques provenant d'un foyer, collectées à une fréquence d'une mesure par minute sur une période allant de 2006 à 2010.

### Variables principales

| Variable | Description |
|---|---|
| Date | Date de la mesure |
| Time | Heure de la mesure |
| Global_active_power | Puissance active globale |
| Voltage | Tension électrique |
| Global_intensity | Intensité électrique |
| Sub_metering_1 | Sous-comptage 1 |
| Sub_metering_2 | Sous-comptage 2 |
| Sub_metering_3 | Sous-comptage 3 |

**Prétraitement :**
- Gestion des valeurs manquantes représentées par `?`.
- Nettoyage et vérification des données.
- Création d'un horodatage unique à partir de Date et Time.
- Préparation des données pour leur transmission dans Kafka.

---

## 5. Architecture générale du projet

Le fonctionnement global est organisé comme suit :

```text
Dataset CSV (UCI)
       |
       v
Préparation et nettoyage des données
       |
       v
Producteur Python (rejeu des mesures)
       |
       v
Apache Kafka
Topic : conso
       |
       +-----------------------+
       |                       |
       v                       v
  Architecture Lambda     Architecture Kappa
  Traitement Batch        Traitement Streaming
       |                       |
       v                       v
 Moyennes horaires       Fenêtres 5 min et 1 h
 et journalières         Détection des pics
       |                       |
       |                       v
       |                 Topic : alertes
       |                       |
       +-----------+-----------+
                   |
                   v
          Comparaison des résultats
                   |
                   v
          Analyse et visualisation
```

---

## 6. Répartition des tâches

### 6.1 Amal — Fondations et architecture Lambda

**Partie théorique :**
- Présenter le pipeline général en cinq étapes appliqué aux compteurs intelligents.
- Expliquer l'architecture Lambda.
- Présenter ses trois couches : Batch Layer, Speed Layer et Serving Layer.
- Expliquer les avantages et les limites : double traitement, duplication du code et coût d'exploitation.

**Partie pratique :**
- Préparer l'environnement Docker.
- Installer et configurer Apache Kafka et Kafka UI.
- Télécharger et nettoyer le dataset UCI.
- Développer un producteur Python qui rejoue les mesures dans Kafka.
- Permettre de régler la vitesse du rejeu.
- Développer le traitement Batch.
- Calculer les moyennes horaires et journalières sur l'historique des données.

**Livrables :**
- `docker-compose.yml`
- Script Python du producteur.
- Script de traitement Batch.
- Captures d'écran de Kafka UI.
- Partie de présentation sur le pipeline et Lambda.

### 6.2 Salma — Architecture Kappa et Streaming

**Partie théorique :**
- Présenter l'architecture Kappa selon Jay Kreps.
- Expliquer le principe d'un seul chemin de traitement : tout est considéré comme un flux.
- Expliquer le rejeu du journal Kafka avec une nouvelle version du traitement.
- Présenter la différence entre Event Time et Processing/Arrival Time.

**Partie pratique :**
- Développer un job Streaming avec Flink ou Spark Structured Streaming.
- Lire les événements depuis le topic Kafka `conso`.
- Calculer les moyennes par fenêtres de 5 minutes et d'une heure.
- Détecter les pics de consommation avec un seuil fixe ou une moyenne glissante + 3 écarts-types.
- Écrire les alertes dans un deuxième topic Kafka nommé `alertes`.
- Démontrer le rejeu Kappa en modifiant le seuil et en relisant les événements depuis l'offset 0.

**Livrables :**
- Job Streaming.
- Topic Kafka `alertes`.
- Démonstration du rejeu des événements.
- Partie de présentation sur Kappa et le Streaming.

### 6.3 Hajar — Lakehouse, comparaison et synthèse

**Partie théorique :**
- Présenter le concept Lakehouse.
- Expliquer les technologies Delta Lake, Apache Iceberg et Apache Hudi.
- Présenter les couches Bronze, Silver et Gold.
- Réaliser un tableau comparatif entre Lambda, Kappa et Lakehouse.
- Présenter les questions permettant de choisir une architecture adaptée.

**Partie pratique :**
- Comparer les résultats Batch et Streaming.
- Vérifier si les moyennes calculées sont identiques.
- Mesurer les différences et la latence.
- Mesurer le débit en messages par seconde et le retard (lag).
- Préparer des graphiques ou un tableau de bord simple.
- Participer à l'assemblage du rapport et des diapositives.

**Livrables :**
- Notebook ou script de comparaison.
- Graphiques.
- Tableau des résultats.
- Partie de présentation sur Lakehouse et la comparaison.
- Contribution au rapport final.

---

## 7. Technologies utilisées

| Technologie | Utilisation |
|---|---|
| Python | Préparation des données et producteur |
| Python csv | Nettoyage et calcul des moyennes batch |
| Apache Kafka | Transmission et stockage des événements |
| Kafka UI | Visualisation des topics et messages |
| Docker | Environnement d'exécution |
| Apache Flink SQL | Fenêtres temporelles et alertes |
| Delta Lake, PyArrow et Matplotlib | Tables locales, comparaison et graphiques |
| Git & GitHub | Gestion du code et collaboration |

---

## 8. Format des messages Kafka

Le producteur et les jobs Flink partagent ce format JSON.

Exemple proposé :

```json
{
  "ts": "2026-01-01 10:00:00",
  "puissance_kw": 1.2,
  "tension": 240.5,
  "intensite": 5.0
}
```

- Amal développe le producteur et envoie les événements.
- Salma lit les événements pour le traitement Streaming.
- Hajar utilise les résultats pour la comparaison et l'analyse.

**Topic principal :** `conso`  
**Topic des alertes :** `alertes`

---

## 9. Organisation du dépôt GitHub

```text
projet7-smart-metering/
│
├── README.md
├── requirements.txt
│
├── data/                         # Données locales, hors Git
├── docker-compose.smartmeter.yml
├── docker-compose.flink.yml
│
├── producer/
│   └── producer.py
│
├── batch/
│   └── batch_analysis.py
│
├── kappa/
│   └── sql/
│
├── comparison/
│   ├── README.md
│   ├── demo.py
│   ├── hourly.sql
│   └── lakehouse.py
│
├── docs/
└── results/
    └── comparaison/
```

Chaque membre doit déposer son code, ses résultats et ses captures d'écran dans le dossier correspondant à sa partie.

---

## 10. Travail collectif

Les trois membres doivent :

- Valider ensemble le format JSON des événements.
- Utiliser le même dépôt GitHub.
- Maintenir le README à jour avec les instructions nécessaires pour relancer le projet.
- Relire les parties réalisées par les autres membres.
- Comprendre le fonctionnement global du projet.
- Effectuer au moins une répétition complète de l'exposé et de la démonstration.

---

## 11. Planning de réalisation

### Étape 1 — Mise en place
- Amal prépare Docker, Kafka et le producteur.
- Salma et Hajar révisent le chapitre 2 et choisissent les outils.
- Les trois membres valident le format des messages.

### Étape 2 — Développement en parallèle
- Amal termine le traitement Batch.
- Salma développe le traitement Streaming et les alertes.
- Hajar prépare les scripts de mesure et les graphiques.

### Étape 3 — Intégration et comparaison
- Connecter les différentes parties.
- Comparer les résultats Batch et Streaming.
- Tester le rejeu Kappa.
- Vérifier les performances.

### Étape 4 — Préparation de l'exposé
- Rédiger les diapositives de chaque partie.
- Assembler le rapport.
- Effectuer une relecture collective.
- Répéter la présentation et la démonstration.

---

## 12. Répartition de la présentation orale

| Partie | Responsable | Contenu |
|---|---|---|
| Introduction et contexte | Amal | Problématique, dataset, pipeline et Lambda |
| Architecture Kappa | Salma | Principe, rejeu Kafka et Streaming |
| Lakehouse et conclusion | Hajar | Bronze/Silver/Gold, comparaison et choix d'architecture |
| Démonstration pratique | Les trois | Rejeu, alertes et comparaison |

---

## 13. Critères de comparaison

Pour comparer correctement Batch et Streaming, nous devons :

- Utiliser les mêmes données et la même période.
- Comparer les moyennes horaires calculées par les deux traitements.
- Mesurer les différences entre les résultats.
- Mesurer la latence.
- Mesurer le débit en messages par seconde.
- Observer le retard de traitement (lag).

**Attention :**
- Pour calculer une moyenne globale à partir de plusieurs groupes, conserver la somme et le nombre de mesures, puis diviser à la fin. Ne pas calculer la moyenne de moyennes.
- Utiliser l'horodatage contenu dans chaque mesure, et non l'heure du système.
- Accélérer le rejeu des données pour faciliter la démonstration (par exemple, une heure de données par seconde).

---

## 14. Résultat attendu

À la fin du projet, nous devons disposer d'une solution expérimentale permettant de :

1. Lire un dataset réel de consommation électrique.
2. Simuler l'arrivée des mesures en temps réel.
3. Transmettre les événements avec Kafka.
4. Calculer des moyennes historiques avec Batch.
5. Calculer des moyennes périodiques et détecter les pics avec Streaming.
6. Générer des alertes de consommation.
7. Comparer les architectures et leurs performances.
8. Présenter les résultats dans un rapport et une démonstration.

---

**Projet réalisé par : Amal, Salma et Hajar.**
## Documentation

### Architecture Lambda
Voir [docs/lambda_architecture.md](docs/lambda_architecture.md).

### Avancement de la partie Amal
Voir [docs/amal_status.md](docs/amal_status.md).

## Installation

```powershell
py -m pip install -r requirements.txt
```

Suivre le [guide Kafka et Flink](docs/guide_execution.md) pour les alertes de Salma.
La [démonstration de Hajar](comparison/README.md) utilise un cluster temporaire indépendant.
