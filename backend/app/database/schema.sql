
-- PRAGMA foreign_keys = ON;
-- -- Ce PRAGMA ne persiste PAS entre connexions SQLite.
-- -- Il doit être ré-exécuté à CHAQUE ouverture de connexion côté application
-- -- (ex: dans app/utils/db.py, juste après sqlite3.connect()), sinon les
-- -- ON DELETE CASCADE / SET NULL ne seront pas appliqués en production.

-- -- ----------------------------------------------------------------------------
-- -- 1. UTILISATEURS — compte de connexion, commun à tous les rôles
-- -- ----------------------------------------------------------------------------
-- CREATE TABLE utilisateurs (
--     id                  INTEGER PRIMARY KEY AUTOINCREMENT,
--     nom                 TEXT NOT NULL,
--     prenom              TEXT NOT NULL,
--     email               TEXT NOT NULL UNIQUE,
--     mot_de_passe_hash   TEXT NOT NULL, 
--     role                TEXT NOT NULL CHECK (role IN (
--                             'administrateur',
--                             'responsable_etudiants',
--                             'responsable_stages',
--                             'etudiant',
--                             'encadrant'
--                         )),
--     actif               INTEGER NOT NULL DEFAULT 1 CHECK (actif IN (0, 1)),
--     date_creation       TEXT NOT NULL DEFAULT (datetime('now')),
--     derniere_connexion  TEXT
-- );

-- CREATE INDEX idx_utilisateurs_email ON utilisateurs(email);
-- CREATE INDEX idx_utilisateurs_role  ON utilisateurs(role);

-- -- ----------------------------------------------------------------------------
-- -- 2. ETUDIANTS — profil détaillé, 1-1 avec un utilisateur de rôle 'etudiant'
-- -- ----------------------------------------------------------------------------
-- CREATE TABLE etudiants (
--     id                  INTEGER PRIMARY KEY AUTOINCREMENT,
--     utilisateur_id      INTEGER NOT NULL UNIQUE
--                             REFERENCES utilisateurs(id) ON DELETE CASCADE,
--     sexe                TEXT CHECK (sexe IN ('M', 'F')),
--     date_naissance      TEXT,
--     nationalite         TEXT,
--     numero_passeport    TEXT,
--     numero_cni          TEXT,
--     numero_consulaire   TEXT UNIQUE,
--     adresse             TEXT,
--     ville               TEXT,
--     code_postal         TEXT,
--     telephone           TEXT,
--     universite          TEXT,
--     formation           TEXT,
--     niveau_etude        TEXT,
--     date_arrivee_france TEXT,
--     situation           TEXT NOT NULL DEFAULT 'actif' CHECK (situation IN (
--                             'actif', 'diplome', 'parti', 'suspendu'
--                         )),
--     date_creation       TEXT NOT NULL DEFAULT (datetime('now')),
--     date_maj            TEXT NOT NULL DEFAULT (datetime('now'))
-- );

-- CREATE INDEX idx_etudiants_universite ON etudiants(universite);
-- CREATE INDEX idx_etudiants_ville      ON etudiants(ville);
-- CREATE INDEX idx_etudiants_situation  ON etudiants(situation);

-- -- ----------------------------------------------------------------------------
-- -- 3. DOCUMENTS — pièces administratives rattachées à un étudiant
-- -- ----------------------------------------------------------------------------
-- CREATE TABLE documents (
--     id                  INTEGER PRIMARY KEY AUTOINCREMENT,
--     etudiant_id         INTEGER NOT NULL
--                             REFERENCES etudiants(id) ON DELETE CASCADE,
--     type_document       TEXT NOT NULL CHECK (type_document IN (
--                             'passeport', 'carte_consulaire', 'certificat_scolarite',
--                             'carte_sejour', 'photo', 'cv', 'lettre_motivation',
--                             'convention', 'rapport_stage', 'attestation', 'certificat'
--                         )),
--     nom_fichier         TEXT NOT NULL,
--     chemin_fichier      TEXT NOT NULL,
--     taille_octets       INTEGER CHECK(taille_octets >=0),
--     statut              TEXT NOT NULL DEFAULT 'en_attente' CHECK (statut IN (
--                             'en_attente', 'valide', 'rejete', 'expire'
--                         )),
--     date_depot          TEXT NOT NULL DEFAULT (datetime('now')),
--     date_expiration      TEXT,
--     valide_par          INTEGER REFERENCES utilisateurs(id) ON DELETE SET NULL,
--     date_validation     TEXT
-- );

-- CREATE INDEX idx_documents_etudiant ON documents(etudiant_id);
-- CREATE INDEX idx_documents_type     ON documents(type_document);
-- CREATE INDEX idx_documents_statut   ON documents(statut);

-- -- ----------------------------------------------------------------------------
-- -- 4. OFFRES_STAGE — offres publiées par les services de l'ambassade
-- -- ----------------------------------------------------------------------------
-- CREATE TABLE offres_stage (
--     id                  INTEGER PRIMARY KEY AUTOINCREMENT,
--     titre               TEXT NOT NULL,
--     description         TEXT,
--     service_accueil     TEXT NOT NULL,
--     date_debut          TEXT NOT NULL,
--     date_fin            TEXT NOT NULL,
--     nombre_places       INTEGER NOT NULL DEFAULT 1 CHECK (nombre_places >= 0),
--     places_restantes    INTEGER NOT NULL DEFAULT 1 CHECK (places_restantes >= 0),
--     statut              TEXT NOT NULL DEFAULT 'ouverte' CHECK (statut IN (
--                             'ouverte', 'fermee', 'pourvue', 'annulee'
--                         )),
--     cree_par            INTEGER REFERENCES utilisateurs(id) ON DELETE SET NULL,
--     date_creation       TEXT NOT NULL DEFAULT (datetime('now')),
--     CHECK (date_fin > date_debut)
-- );

-- CREATE INDEX idx_offres_statut  ON offres_stage(statut);
-- CREATE INDEX idx_offres_service ON offres_stage(service_accueil);

-- -- ----------------------------------------------------------------------------
-- -- 5. CANDIDATURES — dépôt de candidature d'un étudiant/stagiaire à une offre
-- -- ----------------------------------------------------------------------------
-- CREATE TABLE candidatures (
--     id                  INTEGER PRIMARY KEY AUTOINCREMENT,
--     etudiant_id         INTEGER NOT NULL
--                             REFERENCES etudiants(id) ON DELETE CASCADE,
--     offre_id            INTEGER NOT NULL
--                             REFERENCES offres_stage(id) ON DELETE CASCADE,
--     cv_document_id              INTEGER REFERENCES documents(id) ON DELETE SET NULL,
--     lettre_motivation_document_id INTEGER REFERENCES documents(id) ON DELETE SET NULL,
--     etat                TEXT NOT NULL DEFAULT 'en_attente' CHECK (etat IN (
--                             'en_attente', 'acceptee', 'refusee', 'retiree'
--                         )),
--     commentaire_responsable TEXT,
--     traite_par          INTEGER REFERENCES utilisateurs(id) ON DELETE SET NULL,
--     date_candidature    TEXT NOT NULL DEFAULT (datetime('now')),
--     date_traitement     TEXT,
--     UNIQUE (etudiant_id, offre_id)
-- );

-- CREATE INDEX idx_candidatures_etudiant ON candidatures(etudiant_id);
-- CREATE INDEX idx_candidatures_offre    ON candidatures(offre_id);
-- CREATE INDEX idx_candidatures_etat     ON candidatures(etat);

-- -- ----------------------------------------------------------------------------
-- -- 6. ENCADRANTS — personnel de l'ambassade encadrant les stagiaires
-- -- ----------------------------------------------------------------------------
-- CREATE TABLE encadrants (
--     id                  INTEGER PRIMARY KEY AUTOINCREMENT,
--     utilisateur_id      INTEGER UNIQUE
--                             REFERENCES utilisateurs(id) ON DELETE SET NULL,
--     service             TEXT NOT NULL,
--     telephone           TEXT,
--     actif               INTEGER NOT NULL DEFAULT 1 CHECK (actif IN (0, 1))
-- );

-- CREATE INDEX idx_encadrants_service ON encadrants(service);

-- -- ----------------------------------------------------------------------------
-- -- 7. STAGIAIRES — résulte d'une candidature acceptée
-- -- ----------------------------------------------------------------------------
-- CREATE TABLE stagiaires (
--     id                  INTEGER PRIMARY KEY AUTOINCREMENT,
--     candidature_id      INTEGER NOT NULL UNIQUE
--                             REFERENCES candidatures(id) ON DELETE CASCADE,
--     encadrant_id        INTEGER REFERENCES encadrants(id) ON DELETE SET NULL,
--     date_debut          TEXT NOT NULL,
--     date_fin            TEXT NOT NULL,
--     date_fin_reelle TEXT,
--     convention_document_id INTEGER REFERENCES documents(id) ON DELETE SET NULL,
--     rapport_document_id    INTEGER REFERENCES documents(id) ON DELETE SET NULL,
--     statut              TEXT NOT NULL DEFAULT 'en_cours' CHECK (statut IN (
--                             'en_cours', 'termine', 'interrompu'
--                         )),
--     date_creation       TEXT NOT NULL DEFAULT (datetime('now')),
--     CHECK (date_fin > date_debut)
-- );

-- CREATE INDEX idx_stagiaires_encadrant ON stagiaires(encadrant_id);
-- CREATE INDEX idx_stagiaires_statut    ON stagiaires(statut);

-- -- ----------------------------------------------------------------------------
-- -- 8. EVALUATIONS — évaluation finale (ou intermédiaire) d'un stagiaire
-- -- ----------------------------------------------------------------------------
-- CREATE TABLE evaluations (
--     id                  INTEGER PRIMARY KEY AUTOINCREMENT,
--     stagiaire_id        INTEGER NOT NULL
--                             REFERENCES stagiaires(id) ON DELETE CASCADE,
--     type_evaluation     TEXT NOT NULL DEFAULT 'finale' CHECK (type_evaluation IN (
--                             'intermediaire', 'finale'
--                         )),
--     note                REAL CHECK (note >= 0 AND note <= 20),
--     mention             TEXT CHECK (mention IN (
--                             'insuffisant', 'satisfaisant', 'bien', 'tres_bien', 'excellent'
--                         )),
--     commentaire         TEXT,
--     evalue_par          INTEGER REFERENCES utilisateurs(id) ON DELETE SET NULL,
--     date_evaluation     TEXT NOT NULL DEFAULT (datetime('now')),
--     CHECK (note IS NOT NULL OR mention IS NOT NULL),
--     UNIQUE (stagiaire_id, type_evaluation)
-- );

-- CREATE INDEX idx_evaluations_stagiaire ON evaluations(stagiaire_id);

-- -- ----------------------------------------------------------------------------
-- -- 9. NOTIFICATIONS — notifications in-app (doublées par email côté service)
-- -- ----------------------------------------------------------------------------
-- CREATE TABLE notifications (
--     id                  INTEGER PRIMARY KEY AUTOINCREMENT,
--     utilisateur_id      INTEGER NOT NULL
--                             REFERENCES utilisateurs(id) ON DELETE CASCADE,
--     type                TEXT NOT NULL CHECK (type IN (
--                             'candidature_acceptee', 'candidature_refusee',
--                             'document_expire', 'fin_de_stage',
--                             'document_demande', 'information'
--                         )),
--     message             TEXT NOT NULL,
--     lien                TEXT,
--     lu                  INTEGER NOT NULL DEFAULT 0 CHECK (lu IN (0, 1)),
--     date_creation       TEXT NOT NULL DEFAULT (datetime('now'))
-- );

-- CREATE INDEX idx_notifications_utilisateur ON notifications(utilisateur_id);
-- CREATE INDEX idx_notifications_lu          ON notifications(lu);

-- -- ----------------------------------------------------------------------------
-- -- 10. CONSENTEMENTS_RGPD — traçabilité du consentement (conformité RGPD)
-- -- ----------------------------------------------------------------------------
-- CREATE TABLE consentements_rgpd (
--     id                  INTEGER PRIMARY KEY AUTOINCREMENT,
--     utilisateur_id      INTEGER NOT NULL
--                             REFERENCES utilisateurs(id) ON DELETE CASCADE,
--     type_consentement   TEXT NOT NULL CHECK (type_consentement IN (
--                             'collecte_donnees', 'partage_consulat',
--                             'communication_email', 'communication_sms'
--                         )),
--     consenti            INTEGER NOT NULL CHECK (consenti IN (0, 1)),
--     date_consentement   TEXT NOT NULL DEFAULT (datetime('now')),
--     adresse_ip          TEXT
-- );

-- CREATE INDEX idx_consentements_utilisateur ON consentements_rgpd(utilisateur_id);

-- -- ----------------------------------------------------------------------------
-- -- 11. AUDIT_LOGS — journalisation des actions sensibles (sécurité / RGPD)
-- -- ----------------------------------------------------------------------------
-- CREATE TABLE audit_logs (
--     id                  INTEGER PRIMARY KEY AUTOINCREMENT,
--     utilisateur_id      INTEGER REFERENCES utilisateurs(id) ON DELETE SET NULL,
--     action              TEXT NOT NULL,           -- ex: 'creation', 'modification', 'suppression', 'connexion'
--     entite              TEXT NOT NULL,           -- ex: 'etudiant', 'candidature', 'document'
--     entite_id           INTEGER,
--     details             TEXT,                    -- JSON libre (avant/après, etc.)
--     adresse_ip          TEXT,
--     date_action         TEXT NOT NULL DEFAULT (datetime('now'))
-- );

-- CREATE INDEX idx_audit_utilisateur ON audit_logs(utilisateur_id);
-- CREATE INDEX idx_audit_entite      ON audit_logs(entite, entite_id);
-- CREATE INDEX idx_audit_date        ON audit_logs(date_action);

-- -- ----------------------------------------------------------------------------
-- -- 12. PARAMETRES_APPLICATION — configuration clé/valeur pilotée par l'admin
-- -- ----------------------------------------------------------------------------
-- CREATE TABLE parametres_application (
--     id                  INTEGER PRIMARY KEY AUTOINCREMENT,
--     cle                 TEXT NOT NULL UNIQUE,
--     valeur              TEXT NOT NULL,
--     description         TEXT,
--     date_maj            TEXT NOT NULL DEFAULT (datetime('now'))
-- );

-- -- ----------------------------------------------------------------------------
-- -- TRIGGERS — maintien automatique des places restantes sur les offres
-- -- ----------------------------------------------------------------------------

-- -- Décrémente les places restantes quand une candidature passe à 'acceptee'
-- CREATE TRIGGER trg_candidature_acceptee
-- AFTER UPDATE OF etat ON candidatures
-- WHEN NEW.etat='acceptee'
-- AND OLD.etat<>'acceptee'
-- BEGIN

-- UPDATE offres_stage
-- SET places_restantes =
-- CASE
-- WHEN places_restantes>0 THEN places_restantes-1
-- ELSE 0
-- END,

-- statut =
-- CASE
-- WHEN places_restantes<=1 THEN 'pourvue'
-- ELSE statut
-- END

-- WHERE id=NEW.offre_id;

-- END;

-- -- Réincrémente si une candidature acceptée est finalement refusée/retirée
-- CREATE TRIGGER trg_candidature_annulee
-- AFTER UPDATE OF etat ON candidatures
-- WHEN OLD.etat = 'acceptee' AND NEW.etat != 'acceptee'
-- BEGIN
--     UPDATE offres_stage
--     SET places_restantes = places_restantes + 1,
--         statut = CASE WHEN statut = 'pourvue' THEN 'ouverte' ELSE statut END
--     WHERE id = NEW.offre_id;
-- END;

-- -- Met à jour date_maj sur les étudiants à chaque modification
-- CREATE TRIGGER trg_etudiants_date_maj
-- AFTER UPDATE ON etudiants
-- BEGIN
--     UPDATE etudiants SET date_maj = datetime('now') WHERE id = NEW.id;
-- END;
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
                            'agent_stages',
                            'agent_suivi_etudiants',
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
    encadrant_id    INTEGER NOT NULL REFERENCES utilisateurs(id) ON DELETE RESTRICT,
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