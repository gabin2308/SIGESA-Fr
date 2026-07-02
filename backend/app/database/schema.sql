-- =====================================================================
-- SIGESACAM-FR — Schéma de base de données (V1)
-- Système Intégré de Gestion des Étudiants et des Stagiaires
-- Ambassade du Cameroun en France — Service Culturel
--
-- SGBD : SQLite (dev) — raw SQL, pas d'ORM
-- Convention : snake_case, dates en TEXT (ISO 8601), booléens en INTEGER (0/1)
-- =====================================================================

PRAGMA foreign_keys = ON;

-- ---------------------------------------------------------------------
-- MODULE 1 — Gestion des utilisateurs et des rôles
-- ---------------------------------------------------------------------

CREATE TABLE utilisateurs (
    id                  INTEGER PRIMARY KEY AUTOINCREMENT,
    identifiant         TEXT NOT NULL UNIQUE,
    email               TEXT NOT NULL UNIQUE,
    mot_de_passe_hash   TEXT NOT NULL,
    role                TEXT NOT NULL CHECK (role IN (
                            'administrateur',
                            'agent',
                            'encadrant',
                            'etudiant',
                            'candidat'
                        )),
    actif               INTEGER NOT NULL DEFAULT 1 CHECK (actif IN (0, 1)),
    date_creation        TEXT NOT NULL DEFAULT (datetime('now')),
    derniere_connexion   TEXT
);

CREATE INDEX idx_utilisateurs_role ON utilisateurs(role);

-- ---------------------------------------------------------------------
-- Services de l'ambassade (rattachement offres de stage / stagiaires)
-- ---------------------------------------------------------------------

CREATE TABLE services (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    nom          TEXT NOT NULL UNIQUE,
    description  TEXT
);

-- ---------------------------------------------------------------------
-- MODULE 2 — Gestion des étudiants
-- ---------------------------------------------------------------------

CREATE TABLE etudiants (
    id                  INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id             INTEGER NOT NULL UNIQUE REFERENCES utilisateurs(id) ON DELETE CASCADE,
    nom                 TEXT NOT NULL,
    prenom              TEXT NOT NULL,
    date_naissance      TEXT,
    lieu_naissance      TEXT,
    telephone           TEXT,
    adresse             TEXT,
    ville               TEXT,
    code_postal         TEXT,
    universite          TEXT,
    filiere             TEXT,
    niveau_etude        TEXT,
    statut              TEXT NOT NULL DEFAULT 'actif' CHECK (statut IN (
                            'actif', 'fin_cursus', 'retour_pays', 'inactif'
                        )),
    date_creation       TEXT NOT NULL DEFAULT (datetime('now')),
    date_maj            TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE INDEX idx_etudiants_ville ON etudiants(ville);
CREATE INDEX idx_etudiants_universite ON etudiants(universite);
CREATE INDEX idx_etudiants_filiere ON etudiants(filiere);
CREATE INDEX idx_etudiants_statut ON etudiants(statut);

CREATE TABLE historique_statuts_etudiant (
    id                  INTEGER PRIMARY KEY AUTOINCREMENT,
    etudiant_id         INTEGER NOT NULL REFERENCES etudiants(id) ON DELETE CASCADE,
    ancien_statut       TEXT,
    nouveau_statut      TEXT NOT NULL,
    date_changement     TEXT NOT NULL DEFAULT (datetime('now')),
    commentaire         TEXT,
    modifie_par         INTEGER REFERENCES utilisateurs(id) ON DELETE SET NULL
);

CREATE INDEX idx_hist_statut_etudiant ON historique_statuts_etudiant(etudiant_id);

-- ---------------------------------------------------------------------
-- Encadrants et agents (personnel de l'ambassade)
-- Déclarés ici car "stagiaires" référence "encadrants" plus bas
-- ---------------------------------------------------------------------

CREATE TABLE encadrants (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id         INTEGER NOT NULL UNIQUE REFERENCES utilisateurs(id) ON DELETE CASCADE,
    nom             TEXT NOT NULL,
    prenom          TEXT NOT NULL,
    poste           TEXT,
    telephone_pro   TEXT,
    service_id      INTEGER REFERENCES services(id) ON DELETE SET NULL,
    date_creation   TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE INDEX idx_encadrants_user ON encadrants(user_id);
CREATE INDEX idx_encadrants_service ON encadrants(service_id);

CREATE TABLE agents (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id         INTEGER NOT NULL UNIQUE REFERENCES utilisateurs(id) ON DELETE CASCADE,
    nom             TEXT NOT NULL,
    prenom          TEXT NOT NULL,
    telephone       TEXT,
    service_id      INTEGER REFERENCES services(id) ON DELETE SET NULL,
    date_creation   TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE INDEX idx_agents_user ON agents(user_id);
CREATE INDEX idx_agents_service ON agents(service_id);
-- ---------------------------------------------------------------------
-- MODULE 5 — Candidats (déclaré ici car les documents/stagiaires en dépendent)
-- ---------------------------------------------------------------------

CREATE TABLE candidats (
    id                          INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id                     INTEGER NOT NULL UNIQUE REFERENCES utilisateurs(id) ON DELETE CASCADE,
    nom                         TEXT NOT NULL,
    prenom                      TEXT NOT NULL,
    email                       TEXT NOT NULL,
    telephone                   TEXT,
    cv_chemin                   TEXT,
    lettre_motivation_chemin    TEXT,
    date_creation               TEXT NOT NULL DEFAULT (datetime('now'))
);

-- ---------------------------------------------------------------------
-- MODULE 4 — Publication des offres de stage
-- ---------------------------------------------------------------------

CREATE TABLE offres_stage (
    id                      INTEGER PRIMARY KEY AUTOINCREMENT,
    service_id              INTEGER NOT NULL REFERENCES services(id) ON DELETE RESTRICT,
    titre                   TEXT NOT NULL,
    description             TEXT NOT NULL,
    profil_recherche        TEXT,
    duree                   TEXT,
    date_debut              TEXT,
    date_fin                TEXT,
    nombre_places           INTEGER NOT NULL DEFAULT 1 CHECK (nombre_places > 0),
    date_limite_candidature TEXT NOT NULL,
    statut                  TEXT NOT NULL DEFAULT 'brouillon' CHECK (statut IN (
                                'brouillon', 'publiee', 'cloturee'
                            )),
    cree_par                INTEGER NOT NULL REFERENCES utilisateurs(id) ON DELETE RESTRICT,
    date_creation           TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE INDEX idx_offres_statut ON offres_stage(statut);
CREATE INDEX idx_offres_service ON offres_stage(service_id);

-- ---------------------------------------------------------------------
-- MODULE 5 — Dépôt et suivi des candidatures
-- ---------------------------------------------------------------------

CREATE TABLE candidatures (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    candidat_id     INTEGER NOT NULL REFERENCES candidats(id) ON DELETE CASCADE,
    offre_id        INTEGER NOT NULL REFERENCES offres_stage(id) ON DELETE CASCADE,
    statut          TEXT NOT NULL DEFAULT 'deposee' CHECK (statut IN (
                        'deposee', 'preselectionnee', 'non_retenue',
                        'entretien', 'acceptee', 'refusee'
                    )),
    date_depot      TEXT NOT NULL DEFAULT (datetime('now')),
    date_maj        TEXT NOT NULL DEFAULT (datetime('now')),
    UNIQUE (candidat_id, offre_id)
);

CREATE INDEX idx_candidatures_candidat ON candidatures(candidat_id);
CREATE INDEX idx_candidatures_offre ON candidatures(offre_id);
CREATE INDEX idx_candidatures_statut ON candidatures(statut);

CREATE TABLE historique_candidature (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    candidature_id  INTEGER NOT NULL REFERENCES candidatures(id) ON DELETE CASCADE,
    statut          TEXT NOT NULL,
    date_changement TEXT NOT NULL DEFAULT (datetime('now')),
    commentaire     TEXT,
    modifie_par     INTEGER REFERENCES utilisateurs(id) ON DELETE SET NULL
);

CREATE INDEX idx_hist_candidature ON historique_candidature(candidature_id);

CREATE TABLE entretiens (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    candidature_id  INTEGER NOT NULL UNIQUE REFERENCES candidatures(id) ON DELETE CASCADE,
    date_entretien  TEXT NOT NULL,
    notes           TEXT,
    appreciation    TEXT
);

-- ---------------------------------------------------------------------
-- MODULE 6 — Gestion des stagiaires et de leur encadrement
-- ---------------------------------------------------------------------

CREATE TABLE stagiaires (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    candidature_id  INTEGER NOT NULL UNIQUE REFERENCES candidatures(id) ON DELETE RESTRICT,
    service_id      INTEGER NOT NULL REFERENCES services(id) ON DELETE RESTRICT,
    encadrant_id    INTEGER NOT NULL REFERENCES encadrants(id) ON DELETE RESTRICT,
    date_debut      TEXT NOT NULL,
    date_fin        TEXT NOT NULL,
    statut          TEXT NOT NULL DEFAULT 'en_cours' CHECK (statut IN (
                        'en_cours', 'termine'
                    )),
    date_creation   TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE INDEX idx_stagiaires_encadrant ON stagiaires(encadrant_id);
CREATE INDEX idx_stagiaires_service ON stagiaires(service_id);
CREATE INDEX idx_stagiaires_statut ON stagiaires(statut);

CREATE TABLE suivi_stage (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    stagiaire_id    INTEGER NOT NULL REFERENCES stagiaires(id) ON DELETE CASCADE,
    date_note       TEXT NOT NULL DEFAULT (datetime('now')),
    note            TEXT NOT NULL,
    auteur_id       INTEGER NOT NULL REFERENCES utilisateurs(id) ON DELETE SET NULL
);

CREATE INDEX idx_suivi_stagiaire ON suivi_stage(stagiaire_id);

CREATE TABLE evaluations_stage (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    stagiaire_id    INTEGER NOT NULL UNIQUE REFERENCES stagiaires(id) ON DELETE CASCADE,
    date_evaluation TEXT NOT NULL DEFAULT (datetime('now')),
    contenu         TEXT NOT NULL,
    note_globale    TEXT,
    evalue_par      INTEGER NOT NULL REFERENCES utilisateurs(id) ON DELETE SET NULL
);

-- ---------------------------------------------------------------------
-- MODULE 3 — Gestion des documents administratifs
-- Rattaché à un étudiant OU à un stagiaire (jamais les deux, jamais aucun)
-- ---------------------------------------------------------------------

CREATE TABLE documents (
    id                      INTEGER PRIMARY KEY AUTOINCREMENT,
    etudiant_id             INTEGER REFERENCES etudiants(id) ON DELETE CASCADE,
    stagiaire_id            INTEGER REFERENCES stagiaires(id) ON DELETE CASCADE,
    type_document           TEXT NOT NULL CHECK (type_document IN (
                                'carte_consulaire', 'certificat_scolarite', 'passeport',
                                'titre_sejour', 'attestation', 'autre'
                            )),
    nom_fichier             TEXT NOT NULL,
    chemin_fichier          TEXT NOT NULL,
    date_upload             TEXT NOT NULL DEFAULT (datetime('now')),
    date_expiration         TEXT,
    statut                  TEXT NOT NULL DEFAULT 'en_attente' CHECK (statut IN (
                                'en_attente', 'valide', 'rejete', 'expire'
                            )),
    commentaire_validation  TEXT,
    valide_par              INTEGER REFERENCES utilisateurs(id) ON DELETE SET NULL,
    date_validation         TEXT,
    CHECK (
        (etudiant_id IS NOT NULL AND stagiaire_id IS NULL)
        OR
        (etudiant_id IS NULL AND stagiaire_id IS NOT NULL)
    )
);

CREATE INDEX idx_documents_etudiant ON documents(etudiant_id);
CREATE INDEX idx_documents_stagiaire ON documents(stagiaire_id);
CREATE INDEX idx_documents_statut ON documents(statut);
CREATE INDEX idx_documents_expiration ON documents(date_expiration);

-- ---------------------------------------------------------------------
-- Administrateurs (personnel avec accès complet au système)
-- ---------------------------------------------------------------------

CREATE TABLE administrateurs (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id         INTEGER NOT NULL UNIQUE REFERENCES utilisateurs(id) ON DELETE CASCADE,
    nom             TEXT NOT NULL,
    prenom          TEXT NOT NULL,
    telephone       TEXT,
    date_creation   TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE INDEX idx_administrateurs_user ON administrateurs(user_id);