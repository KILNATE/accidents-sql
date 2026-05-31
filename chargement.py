import os
import glob
import sqlite3
import pandas as pd

DOSSIER_DONNEES = "data"
FICHIER_SCHEMA = "schema.sql"
BASE_DONNEES = "accidents.db"

COLONNES_CARACTERISTIQUES = {
    "num_acc": "num_acc",
    "accident_id": "num_acc",
    "an": "annee",
    "mois": "mois",
    "jour": "jour",
    "hrmn": "heure_minute",
    "lum": "luminosite",
    "dep": "departement",
    "com": "commune",
    "agg": "agglomeration",
    "atm": "meteo",
    "col": "type_collision",
    "lat": "latitude",
    "long": "longitude",
}

COLONNES_LIEUX = {
    "num_acc": "num_acc",
    "catr": "categorie_route",
    "nbv": "nombre_voies",
    "surf": "etat_surface",
    "vma": "vitesse_max",
}

COLONNES_VEHICULES = {
    "num_acc": "num_acc",
    "id_vehicule": "id_vehicule",
    "num_veh": "numero_vehicule",
    "catv": "categorie_vehicule",
}

COLONNES_USAGERS = {
    "num_acc": "num_acc",
    "id_vehicule": "id_vehicule",
    "num_veh": "numero_vehicule",
    "place": "place",
    "catu": "categorie_usager",
    "grav": "gravite",
    "sexe": "sexe",
    "an_nais": "annee_naissance",
}

ENTIERS = {
    "caracteristiques": ["annee", "mois", "jour", "heure", "luminosite",
                         "agglomeration", "meteo", "type_collision"],
    "lieux": ["categorie_route", "nombre_voies", "etat_surface", "vitesse_max"],
    "vehicules": ["categorie_vehicule"],
    "usagers": ["place", "categorie_usager", "gravite", "sexe", "annee_naissance"],
}


def lire_csv(chemin):
    with open(chemin, "r", encoding="utf-8", errors="replace") as fichier:
        premiere_ligne = fichier.readline()
    separateur = ";" if premiere_ligne.count(";") >= premiere_ligne.count(",") else ","
    donnees = pd.read_csv(chemin, sep=separateur, dtype=str,
                          encoding="utf-8", encoding_errors="replace")
    donnees.columns = [nom.strip().strip(chr(34)).lower() for nom in donnees.columns]
    return donnees


def detecter_type(colonnes):
    ensemble = set(colonnes)
    if "grav" in ensemble and "catu" in ensemble:
        return "usagers"
    if "catv" in ensemble:
        return "vehicules"
    if "catr" in ensemble:
        return "lieux"
    if "atm" in ensemble or "lum" in ensemble:
        return "caracteristiques"
    return None


def type_du_fichier(chemin):
    with open(chemin, "r", encoding="utf-8", errors="replace") as fichier:
        premiere_ligne = fichier.readline()
    separateur = ";" if premiere_ligne.count(";") >= premiere_ligne.count(",") else ","
    colonnes = [nom.strip().strip(chr(34)).lower() for nom in premiere_ligne.strip().split(separateur)]
    return detecter_type(colonnes)


def extraire_heure(heure_minute):
    heures = heure_minute.str.extract(r"(\d{1,2})")[0]
    return pd.to_numeric(heures, errors="coerce").astype("Int64")


def preparer_table(donnees, correspondance, nom_table):
    resultat = pd.DataFrame()
    for colonne_source, colonne_cible in correspondance.items():
        if colonne_source in donnees.columns:
            resultat[colonne_cible] = donnees[colonne_source]

    if nom_table == "caracteristiques":
        if "heure_minute" in resultat.columns:
            resultat["heure"] = extraire_heure(resultat["heure_minute"])
        for axe in ["latitude", "longitude"]:
            if axe in resultat.columns:
                nettoye = resultat[axe].str.replace(",", ".", regex=False)
                resultat[axe] = pd.to_numeric(nettoye, errors="coerce")

    for colonne in ENTIERS.get(nom_table, []):
        if colonne in resultat.columns:
            resultat[colonne] = pd.to_numeric(resultat[colonne], errors="coerce").astype("Int64")

    return resultat


def construire_base():
    if os.path.exists(BASE_DONNEES):
        os.remove(BASE_DONNEES)

    connexion = sqlite3.connect(BASE_DONNEES)
    with open(FICHIER_SCHEMA, "r", encoding="utf-8") as fichier:
        connexion.executescript(fichier.read())

    correspondances = {
        "caracteristiques": COLONNES_CARACTERISTIQUES,
        "lieux": COLONNES_LIEUX,
        "vehicules": COLONNES_VEHICULES,
        "usagers": COLONNES_USAGERS,
    }

    fichiers = glob.glob(os.path.join(DOSSIER_DONNEES, "*.csv"))
    deja_charges = set()

    for chemin in sorted(fichiers):
        type_table = type_du_fichier(chemin)
        if type_table is None or type_table in deja_charges:
            continue

        donnees = lire_csv(chemin)
        table = preparer_table(donnees, correspondances[type_table], type_table)
        table.to_sql(type_table, connexion, if_exists="append", index=False)
        deja_charges.add(type_table)
        print("Table", type_table, ":", len(table), "lignes chargees")

    connexion.commit()
    connexion.close()

    manquantes = {"caracteristiques", "lieux", "vehicules", "usagers"} - deja_charges
    if manquantes:
        print("Attention, tables manquantes :", ", ".join(sorted(manquantes)))
    else:
        print("Base de donnees prete :", BASE_DONNEES)


if __name__ == "__main__":
    construire_base()
