# Lakehouse et comparaison du batch avec le streaming

**Projet 7, compteurs électriques intelligents. Contribution de Hajar.**

Sur les 1 440 relevés du 17 décembre 2006, les moyennes horaires du batch et de Flink concordent à quatre décimales. Les deux traitements repèrent les mêmes cinq heures de pic. Le maximum de la journée atteint **7,064 kW entre 9 h et 10 h**. Sur cette heure, la moyenne ne dépasse pas 2,5491 kW. Une alerte fondée uniquement sur la moyenne aurait donc manqué ce pic.

## Du relevé brut à la table de résultats

Un Lakehouse associe le stockage de fichiers à des fonctions de gestion de tables, dont les transactions et le suivi des versions. Nous avons choisi [Delta Lake](https://docs.delta.io/) et son journal de transactions pour créer trois tables locales. Leur organisation reprend le [modèle Bronze, Silver et Gold](https://docs.databricks.com/aws/en/lakehouse/medallion).

| Couche | Contenu du test | Utilité |
|---|---|---|
| Bronze | Les 1 442 relevés UCI avec les colonnes d’origine sous forme de texte | Retrouver une valeur avant transformation |
| Silver | Les horodatages et les valeurs numériques validés pour le rejeu | Alimenter le producteur avec des mesures uniques et ordonnées |
| Gold | Une ligne par heure avec les deux moyennes, les effectifs, les maximums, le statut du pic et la latence | Examiner les écarts et alimenter le bilan horaire |

D’autres technologies répondent à des besoins voisins. [Apache Iceberg](https://iceberg.apache.org/docs/latest/evolution/) permet de faire évoluer le schéma et le partitionnement. [Apache Hudi](https://hudi.apache.org/docs/overview/) facilite les mises à jour par clé et la lecture des changements. Dans un parc de compteurs, une clé formée de l’identifiant du compteur et de l’horodatage distinguerait les foyers qui émettent à la même minute. L’expérience porte uniquement sur Delta Lake et un foyer.

## Protocole de comparaison

Le [jeu de données UCI de G. Hebrail et A. Berard](https://doi.org/10.24432/C58K54) contient une mesure par minute. Nous avons retenu la première journée complète de l’historique, le 17 décembre 2006. Le batch d’Amal fournit les moyennes sur tout le fichier nettoyé. Nous sélectionnons les 24 lignes de cette journée.

Le job de Salma envoie uniquement les fenêtres dont le maximum atteint le seuil. Sur cette journée, une comparaison limitée aux alertes horaires aurait exclu 19 heures. Un job [Flink SQL](../comparison/hourly.sql) reprend donc la même fenêtre horaire sans filtrer le maximum. Il publie les résultats sur un topic dédié dans un cluster isolé.

Les [fenêtres fixes de Flink](https://nightlies.apache.org/flink/flink-docs-release-2.1/docs/dev/table/sql/queries/window-tvf/) suivent l’horodatage de la mesure. Par exemple, la fenêtre de 9 h inclut 9 h 00 et exclut 10 h 00. Le watermark suit la plus grande heure observée avec un décalage de cinq secondes. À minuit, il indique encore 23 h 59 min 55 s. La mesure de 00 h 01 le fait avancer au-delà de minuit. Les deux minutes du lendemain ferment donc la dernière fenêtre sans entrer dans le bilan du 17.

Pour chaque heure, nous divisons la somme des puissances par le nombre de mesures. La puissance moyenne s’exprime en kW. L’énergie consommée sur une durée s’exprimerait en kWh. Nous vérifions que les deux traitements comptent 60 relevés et nous calculons la valeur absolue de la différence des moyennes. Le batch arrondit à quatre décimales, ce qui justifie une tolérance de 0,00005 kW. Nous vérifions aussi les maximums et le franchissement du seuil inclusif de 5 kW.

## Résultats horaires

| Heure | Batch (kW) | Flink (kW) | Écart absolu (kW) | Maximum (kW) | Pic |
|---|---:|---:|---:|---:|---|
| 00 h | 1,8825 | 1,882467 | 0,000033 | 3,038 | Non |
| 01 h | 3,3494 | 3,349400 | 0,000000 | 5,282 | Oui |
| 09 h | 2,5491 | 2,549067 | 0,000033 | 7,064 | Oui |
| 18 h | 3,6971 | 3,697100 | 0,000000 | 6,254 | Oui |
| 23 h | 0,4377 | 0,437733 | 0,000033 | 1,116 | Non |

L’écart absolu maximal, environ 0,0000333 kW, reste inférieur à la tolérance. Les points Flink se superposent à la courbe du batch. Le [tableau complet](../results/comparaison/comparaison.csv) permet de contrôler les 24 heures.

![Moyennes horaires du batch et de Flink](../results/comparaison/moyennes.png)

Les cinq heures dont le maximum atteint 5 kW commencent à 1 h, 9 h, 10 h, 15 h et 18 h. Une heure peut contenir plusieurs dépassements. Compter les heures avec pic et compter les minutes au-dessus du seuil donnent donc deux indicateurs différents.

![Maximum de chaque heure et seuil de 5 kW](../results/comparaison/pics.png)

## Performances du rejeu local

| Indicateur | Résultat de référence | Méthode |
|---|---:|---|
| Débit du producteur | 95,35 messages/s | 1 442 messages divisés par 15,1225 s, jusqu’à la confirmation des envois |
| Latence médiane de restitution | 335,69 ms | Médiane des 24 délais entre l’envoi de la mesure qui permet la clôture et la lecture du résultat |
| Retard Kafka | 28 puis 0 message | Offset de fin moins offset validé par le groupe Flink, soit 1 442 − 1 414 puis 1 442 − 1 442 |

Le [journal de l’essai](../results/comparaison/mesures.json) montre les offsets après lecture des résultats. Le [retard Kafka](https://kafka.apache.org/39/operations/monitoring/) peut rester positif tant que Flink n’a pas validé le point de contrôle suivant. La latence mesurée inclut le transport et la lecture par le client. Elle exclut le temps nécessaire pour remplir une heure de données. Le débit dépend du rythme choisi et des ressources de la machine. L’essai ne mesure ni la capacité maximale de Kafka ni le temps d’exécution du batch historique.

## Choix d’architecture

| Approche | Usage dans le projet | Limite à prendre en compte |
|---|---|---|
| Lambda | Rapprocher le batch d’Amal et les calculs rapides du flux | Maintenir deux calculs cohérents et réconcilier leurs résultats |
| Kappa | Relire le journal Kafka avec Flink pour changer le seuil | Prévoir une durée de rétention suffisante et le coût du rejeu |
| Lakehouse | Conserver les relevés et les résultats dans des tables versionnées | Gérer les fichiers, les schémas et la conservation des versions |

Les [approches Lambda et Kappa](https://www.oreilly.com/radar/questioning-the-lambda-architecture/) organisent le calcul. Le Lakehouse peut compléter chacune d’elles pour conserver les données.

1. **Quel délai accepte-t-on pour une alerte ?** Les fenêtres de cinq minutes conviennent mieux à une alerte rapide que le bilan horaire.
2. **Faut-il pouvoir modifier le seuil ?** Le rejeu de Kappa permet de comparer les seuils de 5 et 6 kW sur les mêmes messages.
3. **Quel historique faut-il retrouver ?** Les tables Bronze et Silver permettent de vérifier les relevés à l’origine d’un pic après l’expiration des messages Kafka.
4. **Comment contrôler la justesse des calculs ?** Le batch sert de référence pour vérifier les effectifs et les agrégats du flux sur les mêmes périodes.

Nous proposons de conserver Kappa pour les alertes et Delta Lake pour l’historique, avec un contrôle périodique par le batch. L’essai valide une journée complète, ordonnée et sans trou. Pour évaluer la robustesse du traitement, il faudrait aussi rejouer des mesures tardives et une journée incomplète.
