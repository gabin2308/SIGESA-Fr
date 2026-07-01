import sqlite3
import os
import re  
from flask import current_app, g

BASE_DIR = os.path.dirname(__file__)
SCHEMA_PATH = os.path.join(BASE_DIR, "schema.sql")

_PENDING_COLUMNS = {
    # "etudiants": {
    #     "nationalite": "TEXT",
    # },
}

# ------------------------------------------------------------------
# FONCTIONS DE SÉCURITÉ (Validées par Herozion)
# ------------------------------------------------------------------
def _filtrer_nom_sql(nom: str) -> str:
    """
    Vérifie qu'un nom de table ou de colonne ne contient que des lettres,
    chiffres ou underscores. Bloque net les injections SQL DDL.
    """
    if not nom or not re.match(r"^[a-zA-Z0-9_]+$", nom):
        raise ValueError(f"Structure SQL non autorisée ou dangereuse détectée : {nom}")
    return nom

def _valider_definition_type(definition: str) -> str:
    """Valide que le type de colonne fait partie d'une liste blanche stricte."""
    def_clean = definition.strip().upper()
    TYPES_AUTORISES = ["TEXT", "INTEGER", "BOOLEAN", "DATETIME", "REAL", "BLOB"]
    
    if def_clean not in TYPES_AUTORISES:
        raise ValueError(f"Type SQL non supporté ou non sécurisé : {definition}")
    return def_clean


# ------------------------------------------------------------------
# LOGIQUE DE BASE DE DONNÉES
# ------------------------------------------------------------------
def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(
            current_app.config["DATABASE"],
            detect_types=sqlite3.PARSE_DECLTYPES
        )
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


def close_db(e=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def _table_exists(db, table_name):
    row = db.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name=?",
        (table_name,)
    ).fetchone()
    return row is not None


def _column_exists(db, table_name, column_name):
    # CORRECTION HEROZION : Construction de la requête en amont
    table_safe = _filtrer_nom_sql(table_name)
    pragma_query = f"PRAGMA table_info({table_safe})"
    
    cursor = db.execute(pragma_query)
    rows = cursor.fetchall() 
    return any(row["name"] == column_name for row in rows)


def _apply_pending_migrations(db):
    for table, columns in _PENDING_COLUMNS.items():
        if not _table_exists(db, table):
            continue
        for column, definition in columns.items():
            if not _column_exists(db, table, column):
                table_safe = _filtrer_nom_sql(table)
                column_safe = _filtrer_nom_sql(column)
                type_safe = _valider_definition_type(definition)
                
                # CORRECTION HEROZION : Séparation stricte de la chaîne et de l'exécution
                alter_query = f"ALTER TABLE {table_safe} ADD COLUMN {column_safe} {type_safe}"
                db.execute(alter_query)
    db.commit()


def init_db(app):
    with app.app_context():
        db_path = app.config["DATABASE"]
        os.makedirs(os.path.dirname(db_path), exist_ok=True)

        db_exists = os.path.exists(db_path)
        db = get_db()

        if not db_exists:
            with open(SCHEMA_PATH, "r", encoding="utf-8") as f:
                db.executescript(f.read())
            db.commit()

        _apply_pending_migrations(db)
        close_db()


def init_app(app):
    """À appeler depuis create_app()."""
    app.teardown_appcontext(close_db)
    init_db(app)