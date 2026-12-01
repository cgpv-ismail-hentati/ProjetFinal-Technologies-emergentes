import random
from datetime import date, timedelta
import pandas as pd

# seed permet de fixer le hasard pour obtenir les mêmes données à chaque exécution
# source : https://docs.python.org/3/library/random.html#random.seed
random.seed(42)

# température moyenne de Montréal pour chaque mois (1 = janvier, 12 = décembre), données inspirées de l'IA
temperatures_mois = {
    1: -10, 2: -8, 3: -2, 4: 6, 5: 13, 6: 19,
    7: 21, 8: 20, 9: 15, 10: 8, 11: 2, 12: -6
}

# écart de température de chaque ville par rapport à Montréal
villes = {
    "Montréal": 0,
    "Québec": -2,
    "Sherbrooke": -1.5,
    "Gatineau": -0.5,
    "Saguenay": -3,
    "Victoriaville": -1
}

# période couverte par les données
date_debut = date(2024, 1, 1)
date_fin = date(2025, 12, 31)

# liste qui va contenir toutes les lignes du CSV
lignes = []

for ville in villes:
    decalage = villes[ville]
    jour = date_debut

    while jour <= date_fin:
        moyenne_mois = temperatures_mois[jour.month]
        # source du uniform : https://docs.python.org/3/library/random.html#random.uniform
        temp_moyenne = moyenne_mois + decalage + random.uniform(-5, 5) # variation au hasard entre -5 et 5 pour que chaque jour soit différent
        temp_min = temp_moyenne - random.uniform(3, 7) # entre 3 et 7 degrés sous la moyenne du jour (la nuit est plus froide)
        temp_max = temp_moyenne + random.uniform(3, 7) # entre 3 et 7 degrés au-dessus de la moyenne du jour (l'après-midi est plus chaud)

        # précipitations environ 4 jours sur 10
        if random.random() < 0.4:
            # quantité de pluie ou de neige entre 0.5 mm (petite averse) et 25 mm (grosse pluie)
            precipitations = random.uniform(0.5, 25)
        else:
            precipitations = 0.0

        # vent habituel selon la saison (km/h) : l'hiver est en moyenne plus venteux
        if jour.month == 12 or jour.month <= 3:
            vent = random.uniform(10, 40)
        else:
            vent = random.uniform(5, 30)

        # journée de grand vent possible peu importe la saison (environ 1 jour sur 10)
        if random.random() < 0.1:
            vent = random.uniform(40, 70)

        # à partir d'ici, on est revenu au niveau du while : exécuté pour CHAQUE jour
        ligne = {
            "date": jour,
            "ville": ville,
            "temp_moy": round(temp_moyenne, 1), # arrondir à une décimale https://docs.python.org/3/library/functions.html#round
            "temp_min": round(temp_min, 1),
            "temp_max": round(temp_max, 1),
            "precipitations": round(precipitations, 1),
            "vent": round(vent, 1)
        }
        lignes.append(ligne) # ajouter la ligne dans la liste https://docs.python.org/3/tutorial/datastructures.html

        jour = jour + timedelta(days=1) # passer au jour suivant https://docs.python.org/3/library/datetime.html#timedelta-objects

# DataFrame : un tableau avec des lignes et des colonnes https://www.w3schools.com/python/pandas/pandas_dataframes.asp
donnees = pd.DataFrame(lignes)

# enregistrer le tableau dans un fichier CSV
# index=False : ne pas ajouter la colonne de numéros
# encoding="utf-8-sig" : bien afficher les accents (Montréal, Québec)
donnees.to_csv("meteo.csv", index=False, encoding="utf-8-sig")

# len : compter le nombre de lignes
print("Fichier créé avec succès :", len(donnees), "lignes")