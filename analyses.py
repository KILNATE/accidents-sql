import sqlite3
import pandas as pd

from chargement import BASE_DONNEES

LIBELLES_GRAVITE = {1: "Indemne", 2: "Tue", 3: "Blesse hospitalise", 4: "Blesse leger"}

LIBELLES_LUMINOSITE = {
    1: "Plein jour",
    2: "Crepuscule ou aube",
    3: "Nuit sans eclairage",
    4: "Nuit eclairage non allume",
    5: "Nuit eclairage allume",
}

LIBELLES_METEO = {
    1: "Normale",
    2: "Pluie legere",
    3: "Pluie forte",
    4: "Neige ou grele",
    5: "Brouillard ou fumee",
    6: "Vent fort ou tempete",
    7: "Temps eblouissant",
    8: "Temps couvert",
    9: "Autre",
}


def executer(connexion, titre, requete, libelles=None):
    resultat = pd.read_sql_query(requete, connexion)
    if libelles:
        for colonne, table_libelles in libelles.items():
            if colonne in resultat.columns:
                resultat[colonne] = resultat[colonne].map(table_libelles).fillna(resultat[colonne])
    print("\n" + titre)
    print("-" * len(titre))
    print(resultat.to_string(index=False))


def repartition_gravite(connexion):
    requete = """
        SELECT gravite,
               COUNT(*) AS nombre,
               ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS pourcentage
        FROM usagers
        GROUP BY gravite
        ORDER BY nombre DESC
    """
    executer(connexion, "Repartition des usagers par gravite", requete,
             {"gravite": LIBELLES_GRAVITE})


def departements_les_plus_touches(connexion):
    requete = """
        SELECT departement,
               COUNT(*) AS nombre_accidents
        FROM caracteristiques
        GROUP BY departement
        ORDER BY nombre_accidents DESC
        LIMIT 10
    """
    executer(connexion, "Top 10 des departements par nombre d'accidents", requete)


def accidents_par_heure(connexion):
    requete = """
        SELECT heure,
               COUNT(*) AS nombre_accidents
        FROM caracteristiques
        WHERE heure IS NOT NULL
        GROUP BY heure
        ORDER BY heure
    """
    executer(connexion, "Accidents selon l'heure de la journee", requete)


def mortalite_selon_meteo(connexion):
    requete = """
        SELECT c.meteo AS meteo,
               COUNT(*) AS usagers_impliques,
               SUM(CASE WHEN u.gravite = 2 THEN 1 ELSE 0 END) AS tues,
               ROUND(100.0 * SUM(CASE WHEN u.gravite = 2 THEN 1 ELSE 0 END) / COUNT(*), 2)
                   AS taux_mortalite
        FROM usagers u
        JOIN caracteristiques c ON u.num_acc = c.num_acc
        GROUP BY c.meteo
        ORDER BY taux_mortalite DESC
    """
    executer(connexion, "Taux de mortalite selon la meteo", requete,
             {"meteo": LIBELLES_METEO})


def classement_departements_mortalite(connexion):
    requete = """
        WITH statistiques_departement AS (
            SELECT c.departement AS departement,
                   COUNT(*) AS usagers_impliques,
                   SUM(CASE WHEN u.gravite = 2 THEN 1 ELSE 0 END) AS tues
            FROM usagers u
            JOIN caracteristiques c ON u.num_acc = c.num_acc
            GROUP BY c.departement
        )
        SELECT departement,
               usagers_impliques,
               tues,
               ROUND(100.0 * tues / usagers_impliques, 2) AS taux_mortalite,
               RANK() OVER (ORDER BY 100.0 * tues / usagers_impliques DESC) AS rang
        FROM statistiques_departement
        WHERE usagers_impliques >= 100
        ORDER BY rang
        LIMIT 15
    """
    executer(connexion, "Classement des departements par taux de mortalite", requete)


def gravite_selon_vehicule(connexion):
    requete = """
        SELECT v.categorie_vehicule AS categorie_vehicule,
               COUNT(*) AS usagers,
               SUM(CASE WHEN u.gravite IN (2, 3) THEN 1 ELSE 0 END) AS tues_ou_hospitalises,
               ROUND(100.0 * SUM(CASE WHEN u.gravite IN (2, 3) THEN 1 ELSE 0 END) / COUNT(*), 1)
                   AS part_grave
        FROM usagers u
        JOIN vehicules v
            ON u.num_acc = v.num_acc AND u.numero_vehicule = v.numero_vehicule
        GROUP BY v.categorie_vehicule
        HAVING COUNT(*) >= 50
        ORDER BY part_grave DESC
        LIMIT 15
    """
    executer(connexion, "Gravite des blessures selon la categorie de vehicule", requete)


def accidents_selon_luminosite(connexion):
    requete = """
        SELECT luminosite,
               COUNT(*) AS nombre_accidents
        FROM caracteristiques
        GROUP BY luminosite
        ORDER BY nombre_accidents DESC
    """
    executer(connexion, "Accidents selon les conditions de luminosite", requete,
             {"luminosite": LIBELLES_LUMINOSITE})


def evolution_mensuelle(connexion):
    requete = """
        SELECT mois,
               COUNT(*) AS nombre_accidents
        FROM caracteristiques
        GROUP BY mois
        ORDER BY mois
    """
    executer(connexion, "Nombre d'accidents par mois", requete)


def lancer_analyses():
    connexion = sqlite3.connect(BASE_DONNEES)
    repartition_gravite(connexion)
    departements_les_plus_touches(connexion)
    accidents_par_heure(connexion)
    mortalite_selon_meteo(connexion)
    classement_departements_mortalite(connexion)
    gravite_selon_vehicule(connexion)
    accidents_selon_luminosite(connexion)
    evolution_mensuelle(connexion)
    connexion.close()


if __name__ == "__main__":
    lancer_analyses()
