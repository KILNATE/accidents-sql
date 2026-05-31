CREATE TABLE caracteristiques (
    num_acc TEXT PRIMARY KEY,
    annee INTEGER,
    mois INTEGER,
    jour INTEGER,
    heure INTEGER,
    heure_minute TEXT,
    luminosite INTEGER,
    departement TEXT,
    commune TEXT,
    agglomeration INTEGER,
    meteo INTEGER,
    type_collision INTEGER,
    latitude REAL,
    longitude REAL
);

CREATE TABLE lieux (
    num_acc TEXT,
    categorie_route INTEGER,
    nombre_voies INTEGER,
    etat_surface INTEGER,
    vitesse_max INTEGER
);

CREATE TABLE vehicules (
    num_acc TEXT,
    id_vehicule TEXT,
    numero_vehicule TEXT,
    categorie_vehicule INTEGER
);

CREATE TABLE usagers (
    num_acc TEXT,
    id_vehicule TEXT,
    numero_vehicule TEXT,
    place INTEGER,
    categorie_usager INTEGER,
    gravite INTEGER,
    sexe INTEGER,
    annee_naissance INTEGER
);

CREATE INDEX index_lieux_accident ON lieux (num_acc);
CREATE INDEX index_vehicules_accident ON vehicules (num_acc);
CREATE INDEX index_usagers_accident ON usagers (num_acc);
CREATE INDEX index_vehicules_lien ON vehicules (num_acc, numero_vehicule);
CREATE INDEX index_usagers_lien ON usagers (num_acc, numero_vehicule);
