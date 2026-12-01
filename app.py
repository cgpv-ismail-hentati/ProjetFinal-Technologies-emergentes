import streamlit as st
import pandas as pd
import plotly.express as px

# code inspiré de site de documentation du streamlit https://docs.streamlit.io 
# et aidé par Claude pour comprendre, appliquer des concepts et améliorer les commentaires

# configuration de la page : titre de l'onglet du navigateur et mise en page large
st.set_page_config(page_title="MétéoDash", layout="wide")

# fonction qui lit le CSV
# @st.cache_data garde les données en mémoire pour ne pas relire le fichier à chaque clic
@st.cache_data
def charger_donnees():
    donnees = pd.read_csv("meteo.csv")
    # inspiré de Claude
    # on convertit la colonne date (texte) en vraie date
    # on prend la valeur, on la transforme, puis on la remet au même endroit
    donnees["date"] = pd.to_datetime(donnees["date"])
    return donnees # retourne le tableau avec les dates converties
  
donnees = charger_donnees()

# --- barre latérale : filtres ---
st.sidebar.header("Filtres")

# filtre 1: choix de ville
liste_villes = list(donnees["ville"].unique())
ville_choisie = st.sidebar.selectbox("Ville", liste_villes) # crée un menu déroulant: on ne peut choisir qu’une seule option

# filtre 2: plage de dates (par défaut toute la période de CSV)
date_min = donnees["date"].min().date()
date_max = donnees["date"].max().date()
periode = st.sidebar.date_input(
    "Période",
    value=(date_min, date_max),
    min_value=date_min,
    max_value=date_max
)

# pendant que l'utilisateur choisit, il n'y a parfois qu'une seule date sélectionnée
if len(periode) == 2:
    date_debut = periode[0]
    date_fin = periode[1]
else:
    date_debut = periode[0]
    date_fin = periode[0]
    
# Filtre 3 : type de mesure
mesures = {
    "Température moyenne": "temp_moy",
    "Température minimale": "temp_min",
    "Température maximale": "temp_max",
    "Précipitations": "precipitations",
    "Vent": "vent"
}
mesure_choisie = st.sidebar.selectbox("Type de mesure", list(mesures.keys())) # dictionnaire avec clé : nom affiché dans le menu, valeur : nom de la colonne dans le CSV
colonne = mesures[mesure_choisie] # on cherche le vrai nom de la colonne dans le CSV

# unité de la mesure choisie
if colonne == "precipitations":
    unite = "mm"
elif colonne == "vent":
    unite = "km/h"
else:
    unite = "°C"
    
# --- filtres des donnees ---
filtre_ville = donnees["ville"] == ville_choisie
filtre_debut = donnees["date"] >= pd.to_datetime(date_debut)
filtre_fin = donnees["date"] <= pd.to_datetime(date_fin)

donnees_filtrees = donnees[filtre_ville & filtre_debut & filtre_fin]

# --- page principale ---
st.title("MétéoDash")
st.write("Tableau de bord des données météo simulées du Québec (2024-2025)")

if len(donnees_filtrees) == 0:
    st.warning("Aucune donnée pour cette sélection.")
    st.stop()

st.subheader(mesure_choisie + " à " + ville_choisie)

# jour au singulier si une seule journée, sinon "jours" au pluriel
nombre_jours = len(donnees_filtrees)
if nombre_jours == 1:
    texte_jours = "1 jour"
else:
    texte_jours = str(nombre_jours) + " jours"

# exemple : Du 2024-01-01 au 2025-12-31 - 731 jours
st.caption("Du " + str(date_debut) + " au " + str(date_fin) + " - " + texte_jours)

# statistiques résumées de la mesure choisie
# mean() calcule moyenne
moyenne = round(donnees_filtrees[colonne].mean(), 1) # arrondir à 1 décimale
minimum = round(donnees_filtrees[colonne].min(), 1) # la plus petite valeur 
maximum = round(donnees_filtrees[colonne].max(), 1) # la plus grande valeur

# divise la page en 3 colonnes côte à côte
col1, col2, col3 = st.columns(3) # donner un nom à chaque colonne
# metric affiche une valeur en gros caractères
col1.metric("Moyenne", str(moyenne) + " " + unite)
col2.metric("Minimum", str(minimum) + " " + unite)
col3.metric("Maximum", str(maximum) + " " + unite)


# --- graphique 1 : courbe de la mesure choisie dans le temps ---
st.subheader("Évolution dans le temps")
# inspiré de : https://plotly.com/python/line-charts/
graphique_courbe = px.line(
    donnees_filtrees,
    x="date",   # dates sur l'axe horizontal
    y=colonne,  # mesure choisie sur l'axe vertical
    labels={"date": "Date", colonne: mesure_choisie + " (" + unite + ")"}  # noms lisibles des axes
)
st.plotly_chart(graphique_courbe)  # affiche le graphique interactif (zoom, survol)

# --- graphique 2 : barres des précipitations totales par mois ---
st.subheader("Précipitations mensuelles")

# copie des données filtrées pour ajouter une colonne "mois" sans modifier l'original
donnees_mois = donnees_filtrees.copy()
# transforme chaque date en "année-mois", exemple : 2024-01-15 devient "2024-01"
donnees_mois["mois"] = donnees_mois["date"].dt.strftime("%Y-%m")

# regroupe les lignes par mois et additionne les précipitations de chaque mois
precipitations_mois = donnees_mois.groupby("mois")["precipitations"].sum().reset_index()

graphique_barres = px.bar(
    precipitations_mois,
    x="mois",
    y="precipitations",
    labels={"mois": "Mois", "precipitations": "Précipitations totales (mm)"}
)
graphique_barres.update_xaxes(type="category") # affiche les mois comme des catégories (2025-03, 2025-04) au lieu de dates
st.plotly_chart(graphique_barres)

# Tableau des données filtrées
st.subheader("Données brutes")
st.dataframe(
    donnees_filtrees,
    hide_index=True, # cache la colonne des numéros de ligne (0, 1, 2…)
    # affiche la colonne date sans l’heure (2024-01-01 au lieu de 2024-01-01 00:00:00) : aidé par IA
    column_config={
        "date": st.column_config.DateColumn("date", format="YYYY-MM-DD")
    }
)
