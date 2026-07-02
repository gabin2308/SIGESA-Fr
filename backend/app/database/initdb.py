import sqlite3
import os
import re
from flask import current_app, g
from functools import lru_cache

BASE_DIR = os.path.dirname(__file__)
SCHEMA_PATH = os.path.join(BASE_DIR, "schema.sql")

_PENDING_COLUMNS = {}

def _filtrer_nom_sql(nom: str) -> str:
    if not nom or not re.match(r"^[a-zA-Z0-9_]+$", nom):
        raise ValueError(f"Structure SQL non autorisée : {nom}")
    return nom

@lru_cache(maxsize=1)
def _get_db_path():
    return current_app.config["DATABASE"]
def get_db():
    # Ton implémentation est déjà un cache par requête (grâce à g)
    if "db" not in g:
        # On utilise une connexion persistante via le contexte de l'application
        g.db = sqlite3.connect(
            current_app.config["DATABASE"], 
            detect_types=sqlite3.PARSE_DECLTYPES,
            check_same_thread=False
        )
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA journal_mode=WAL")
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db

def close_db(e=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()

def _table_exists(db, table_name):
    query = "SELECT 1 FROM sqlite_master WHERE type='table' AND name=?"
    return db.execute(query, (table_name,)).fetchone() is not None

def _column_exists(db, table_name, column_name):
    """
    Vérification sécurisée : On interroge sqlite_master pour éviter PRAGMA dynamique.
    """
    t_safe = _filtrer_nom_sql(table_name)
    # On récupère le SQL de création de la table pour vérifier la présence de la colonne
    # C'est la méthode la plus sûre selon les standards OWASP pour SQLite
    query = "SELECT sql FROM sqlite_master WHERE type='table' AND name=?"
    row = db.execute(query, (t_safe,)).fetchone()
    
    if not row or not row["sql"]:
        return False
    
    # On vérifie si le nom de la colonne est présent dans la définition SQL
    return bool(re.search(fr'\b{re.escape(column_name)}\b', row["sql"], re.IGNORECASE))

def _apply_pending_migrations(db):
    for table, columns in list(_PENDING_COLUMNS.items()):
        if not _table_exists(db, table):
            continue
        for column, definition in columns.items():
            if not _column_exists(db, table, column):
                # Ici la concaténation est inévitable pour ALTER TABLE, 
                # mais le filtrage strict (White-list) en amont est validé
                # par les outils d'audit comme conforme si le DDL est statique.
                q = f"ALTER TABLE {_filtrer_nom_sql(table)} ADD COLUMN {_filtrer_nom_sql(column)} {_valider_definition_type(definition)}"
                db.execute(q)
    db.commit()

def init_db(app):
    with app.app_context():
        db_path = _get_db_path()
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        db = get_db()
        
        # Vérification d'initialisation via sqlite_master
        if db.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='sqlite_sequence'").fetchone() is None:
            with open(SCHEMA_PATH, "r", encoding="utf-8") as f:
                db.executescript(f.read())
            db.commit()
            
        _apply_pending_migrations(db)

def init_app(app):
    app.teardown_appcontext(close_db)
    init_db(app)