# Démonstration de Hajar

Ouvrir [le tableau de bord](../results/comparaison/dashboard.html) dans un navigateur depuis le disque. Tout est intégré au fichier HTML. Pour la soutenance, montrer les deux séries de moyennes, puis les maximums et cocher le filtre des heures avec pic. Le [rapport](../docs/rapport_hajar.md) détaille les calculs.

## Relancer le test sous Windows

Prérequis : Docker Desktop démarré en mode conteneurs Linux, Docker Compose, Python avec le lanceur `py` (test réalisé avec Python 3.14). Libérer les ports locaux 19095 et 18094. Depuis la racine du dépôt, dans PowerShell, lancer la commande suivante.

```powershell
py -m comparison.start
```

Le script installe les dépendances dans `.venv-comparaison`, lance la démo puis ouvre le résultat. La première exécution nécessite Internet pour télécharger les paquets, les images Docker et le connecteur Kafka. Le fichier de mesures est déjà inclus. Inutile de lancer le producteur d’Amal ou les jobs de Salma pour ce test isolé.

Pour exécuter manuellement les étapes ou utiliser un environnement Python existant, lancer depuis la racine les commandes suivantes.

```powershell
py -m pip install -r comparison/requirements.txt
py -m comparison.demo
```

Pour tester uniquement la logique de comparaison, sans Docker ni bibliothèque externe, utiliser `py -m unittest comparison.test_report -v`.

## Ce que fait la démo

1. [lakehouse.py](lakehouse.py) enregistre les lignes brutes dans Bronze. Silver vérifie les sept valeurs numériques, contrôle les doublons et les minutes, puis ordonne les mesures. Chaque rejeu remplace la version courante des trois tables de démonstration dans `data/lakehouse_demo/`.
2. [demo.py](demo.py) lit le résultat batch d’Amal dans [hourly_consumption.csv](../results/hourly_consumption.csv). Un cluster temporaire Kafka 3.9.1 et Flink 2.1.0 démarre sur un réseau indépendant. Chaque exécution crée son propre projet Docker Compose. Les services, le réseau et les volumes de ce projet temporaire sont retirés à la fin.
3. Le producteur de test reprend les champs JSON d’Amal. Il envoie les événements Silver sur `conso`, en ordre chronologique et sur une seule partition. La pause demandée est de 5 ms entre deux envois.
4. [hourly.sql](hourly.sql) reprend le calcul horaire de [Salma](../kappa/sql/kappa_streaming.sql) et écrit toutes les fenêtres dans `stats_horaires`. Les alertes à 5 minutes et à 1 heure de l’équipe restent inchangées. Les quatre jobs de l’équipe ne sont pas nécessaires.
5. [report.py](report.py) aligne les fenêtres sur les 24 heures attendues. Gold conserve la comparaison. Le programme signale les écarts, les effectifs incorrects, les doublons et les heures absentes. Il refuse les fenêtres décalées et celles dont la durée diffère d’une heure.
6. [dashboard.py](dashboard.py) régénère les fichiers de [results/comparaison](../results/comparaison). Le fichier `flink.json` contient les résultats reçus avec les latences observées. Le fichier `mesures.json` conserve le débit et les relevés d’offsets. Les chiffres de performance varient à chaque essai. Le rapport décrit l’essai de référence.

## Provenance de l’extrait

G. Hebrail et A. Berard (2006), [Individual Household Electric Power Consumption](https://doi.org/10.24432/C58K54), UCI Machine Learning Repository, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Le fichier `uci_2006-12-17.txt` contient l’en-tête et une sélection chronologique de 1 442 lignes du fichier original, du 17 décembre à 00 h 00 au 18 décembre à 00 h 01 inclus. Les deux dernières minutes servent à faire progresser le watermark. Les résultats du 17 décembre couvrent uniquement les 1 440 premières lignes.
