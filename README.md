# Analyse des accidents de la route en France (SQL)

Projet SQL pour analyser les données officielles des accidents corporels de la route en France. Les données viennent du Ministère de l'Intérieur via data.gouv.fr.

Le dataset contient 4 fichiers CSV liés : les caractéristiques de l'accident, le lieu, les véhicules impliqués et les usagers. Je les charge dans une base SQLite et je fais une série d'analyses.

## Ce que ça fait

- Téléchargement des 4 fichiers depuis data.gouv.fr
- Chargement dans SQLite avec détection automatique du type de chaque fichier
- 8 analyses SQL : top départements, mortalité selon la météo, accidents par heure, gravité selon le type de véhicule, classement des départements par taux de mortalité...

## Stack

Python, pandas, SQLite

## Lancer le projet

```bash
pip install -r requirements.txt
python recuperation_donnees.py
python chargement.py
python analyses.py
```

## Structure

```
accidents-sql/
├── schema.sql                schéma des 4 tables + index
├── recuperation_donnees.py   télécharge les CSV depuis data.gouv.fr
├── chargement.py             charge les CSV dans SQLite
├── analyses.py               les requêtes SQL et les résultats
├── requirements.txt
└── data/
```

## Source des données

[Accidents corporels de la circulation — data.gouv.fr](https://www.data.gouv.fr/datasets/bases-de-donnees-annuelles-des-accidents-corporels-de-la-circulation-routiere-annees-de-2005-a-2024/)
