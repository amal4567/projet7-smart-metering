# Fiche d’oral de Hajar

## Présenter la démarche en deux minutes

**Transition après Salma**

« Salma vient de montrer comment Flink détecte les pics. Je vais répondre à deux questions. Comment conserver les mesures pour les retrouver plus tard ? Et est-ce que le traitement en direct donne les mêmes moyennes que le calcul historique d’Amal ? »

**Les trois couches**

« Nous avons utilisé Delta Lake pour créer trois tables. Dans Bronze, je garde les lignes du fichier UCI telles qu’on les reçoit. Dans Silver, je vérifie les valeurs et je regroupe la date et l’heure dans un même champ. Dans Gold, je rassemble les résultats des deux traitements, heure par heure. Si une moyenne paraît étrange, je peux donc retrouver les mesures qui l’expliquent. »

**La comparaison à l’écran**

Ouvre le [tableau de bord](../results/comparaison/dashboard.html) dans un navigateur et montre la courbe bleue et les points verts.

« J’ai choisi une journée complète du même foyer. Le 17 décembre 2006, chaque heure contient 60 mesures. Les points de Flink se superposent à la courbe du batch. L’écart le plus grand vaut environ 0,000033 kW. C’est assez petit pour s’expliquer par l’arrondi du batch à quatre décimales. »

Montre ensuite les barres orange. Coche le filtre du tableau, puis fais lire la ligne de 9 h.

« À 9 h 03, le compteur affiche 7,064 kW, mais la moyenne entre 9 h et 10 h est de 2,5491 kW. Si on déclenchait l’alerte à partir de la moyenne, on manquerait le pic. C’est pour cela qu’on regarde le maximum de chaque heure. Cinq heures atteignent ou dépassent le seuil de 5 kW. »

**Conclusion**

« Sur cet essai local, le producteur a envoyé environ 95 messages par seconde. Le délai médian entre l’envoi qui permet de fermer une fenêtre et la lecture du résultat est d’environ 336 millisecondes. À la fin, le retard Kafka est nul. Pour notre cas, je propose Kappa pour les alertes et le rejeu, Delta Lake pour conserver l’historique et le batch pour vérifier les résultats. »

## Questions possibles de la professeure

**Pourquoi ne pas avoir utilisé uniquement les alertes de Salma ?**

Une heure sans pic n’y figure pas. On aurait donc perdu 19 heures. Le job dédié conserve la même fenêtre horaire et publie aussi les résultats sous le seuil.

**Pourquoi envoyer 1 442 messages pour une journée de 1 440 minutes ?**

Flink suit le temps de l’événement avec cinq secondes de décalage. À minuit, la dernière fenêtre reste ouverte. À 00 h 01, le watermark passe à 00 h 00 min 55 s. La fenêtre de 23 h peut alors être publiée. Les deux minutes du lendemain ne participent pas aux moyennes du 17.

**Est-ce que 336 ms correspond au délai depuis la première mesure de l’heure ?**

Non. La fenêtre doit d’abord se remplir. Le chronomètre commence au moment où le producteur envoie la mesure qui permet sa clôture et s’arrête quand le client reçoit le résultat.

**Le lag mesure-t-il une durée ?**

Ici, il compte les messages dont la lecture reste à valider. On soustrait l’offset validé par Flink de l’offset de fin de la partition Kafka. Lors du premier relevé, 1 442 moins 1 414 donne 28. Au dernier relevé, les deux offsets sont égaux.

**Si deux fenêtres contiennent 10 et 50 mesures, comment faire la moyenne ?**

J’additionne leurs sommes et je divise par 60. Si je n’ai que leurs moyennes, je multiplie chacune par son effectif avant de les additionner et de diviser par 60.

**Que signifie la comparaison des architectures ?**

Lambda combine deux chemins de calcul. Kappa permet de relire un journal avec un seul traitement en flux. Le Lakehouse gère le stockage et les versions des tables. Il peut compléter les deux approches.

**Est-ce une preuve que les deux traitements seront toujours identiques ?**

Non. Cette expérience porte sur une journée ordonnée sans trou. Des messages reçus trop tard ou des lignes manquantes peuvent modifier les résultats. Il faudrait les tester séparément.
