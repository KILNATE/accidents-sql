import os
import urllib.request

from chargement import DOSSIER_DONNEES, type_du_fichier

BASE_URL = "https://www.data.gouv.fr/api/1/datasets/r/"

RESSOURCES = [
    "d0574a19-9005-4fff-92db-050b5fb2c72c",
    "baf4e65e-fe7b-4095-a3a6-d907df102a5e",
    "83f0fb0e-e0ef-47fe-93dd-9aaee851674a",
    "228b3cda-fdfb-4677-bd54-ab2107028d2d",
    "fd30513c-6b11-4a56-b6dc-5ac87728794b",
    "f57b1f58-386d-4048-8f78-2ebe435df868",
    "5a858f9e-a229-4063-b96e-686b44d7739b",
]


def telecharger_donnees():
    if not os.path.isdir(DOSSIER_DONNEES):
        os.makedirs(DOSSIER_DONNEES)

    chemin_temporaire = os.path.join(DOSSIER_DONNEES, "telechargement_en_cours.csv")
    fichiers_trouves = set()

    for identifiant in RESSOURCES:
        if len(fichiers_trouves) == 4:
            break

        print("Telechargement de la ressource", identifiant, "...")
        urllib.request.urlretrieve(BASE_URL + identifiant, chemin_temporaire)
        type_fichier = type_du_fichier(chemin_temporaire)

        if type_fichier is not None and type_fichier not in fichiers_trouves:
            destination = os.path.join(DOSSIER_DONNEES, type_fichier + ".csv")
            os.replace(chemin_temporaire, destination)
            fichiers_trouves.add(type_fichier)
            print("  -> enregistre sous", type_fichier + ".csv")

    if os.path.exists(chemin_temporaire):
        os.remove(chemin_temporaire)

    manquants = {"caracteristiques", "lieux", "vehicules", "usagers"} - fichiers_trouves
    if manquants:
        print("Fichiers non recuperes :", ", ".join(sorted(manquants)))
    else:
        print("Les 4 fichiers ont ete telecharges dans", DOSSIER_DONNEES)


if __name__ == "__main__":
    telecharger_donnees()
