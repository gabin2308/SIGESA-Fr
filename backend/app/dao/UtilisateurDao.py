from app.database.initdb import get_db
from app.models.Utilisateur import Utilisateur
from app.dao.UtilisateurDAOInterface import UtilisateurDAOInterface


class UtilisateurDaoSQLite(UtilisateurDAOInterface):
    def __init__(self, db=None):
        self._db_override = db

    @property
    def db(self):
        """Récupère la connexion à chaque appel pour éviter d'utiliser une connexion fermée."""
        return self._db_override or get_db()
    # ------------------------------------------------------------------
    # CREATE
    # ------------------------------------------------------------------
    def create(self, utilisateur):
        cursor = self.db.cursor()
        cursor.execute(
            """
            INSERT INTO utilisateurs (identifiant, email, mot_de_passe_hash, role, actif)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                utilisateur.identifiant,
                utilisateur.email,
                utilisateur.mot_de_passe_hash,
                utilisateur.role,
                utilisateur.actif,
            )
        )
        self.db.commit()
        utilisateur.id = cursor.lastrowid
        return utilisateur

    # ------------------------------------------------------------------
    # READ
    # ------------------------------------------------------------------
    def get_utilisateur_by_id(self, utilisateur_id):
        cursor = self.db.cursor()
        cursor.execute("SELECT * FROM utilisateurs WHERE id = ?", (utilisateur_id,))
        row = cursor.fetchone()
        return Utilisateur(dict(row)) if row else None

    def get_utilisateur_by_identifiant(self, identifiant):
        cursor = self.db.cursor()
        cursor.execute("SELECT * FROM utilisateurs WHERE identifiant = ?", (identifiant,))
        row = cursor.fetchone()
        return Utilisateur(dict(row)) if row else None

    def get_utilisateur_by_email(self, email):
        cursor = self.db.cursor()
        cursor.execute("SELECT * FROM utilisateurs WHERE email = ?", (email,))
        row = cursor.fetchone()
        
        if row:
            data = dict(row)
            print(f"DEBUG SQL: {data}") # Affiche ceci dans ton terminal Flask
            return Utilisateur(data)
        return None

    def get_all_utilisateurs(self, role=None, actif=None):
        query = "SELECT * FROM utilisateurs WHERE 1=1"
        params = []

        if role is not None:
            query += " AND role = ?"
            params.append(role)

        if actif is not None:
            query += " AND actif = ?"
            params.append(1 if actif else 0)

        query += " ORDER BY date_creation DESC"

        cursor = self.db.cursor()
        cursor.execute(query, params)
        rows = cursor.fetchall()
        return [Utilisateur(dict(row)) for row in rows]

    def exists_by_identifiant(self, identifiant):
        cursor = self.db.cursor()
        cursor.execute("SELECT 1 FROM utilisateurs WHERE identifiant = ?", (identifiant,))
        return cursor.fetchone() is not None

    def exists_by_email(self, email):
        cursor = self.db.cursor()
        cursor.execute("SELECT 1 FROM utilisateurs WHERE email = ?", (email,))
        return cursor.fetchone() is not None

    # ------------------------------------------------------------------
    # UPDATE
    # ------------------------------------------------------------------
    def update(self, utilisateur):
        cursor = self.db.cursor()
        cursor.execute(
            """
            UPDATE utilisateurs
            SET identifiant = ?, email = ?, role = ?, actif = ?
            WHERE id = ?
            """,
            (
                utilisateur.identifiant,
                utilisateur.email,
                utilisateur.role,
                utilisateur.actif,
                utilisateur.id,
            )
        )
        self.db.commit()
        return utilisateur

    def update_mot_de_passe(self, utilisateur_id, mot_de_passe_hash):
        cursor = self.db.cursor()
        cursor.execute(
            "UPDATE utilisateurs SET mot_de_passe_hash = ? WHERE id = ?",
            (mot_de_passe_hash, utilisateur_id)
        )
        self.db.commit()

    def update_derniere_connexion(self, utilisateur_id):
        cursor = self.db.cursor()
        cursor.execute(
            "UPDATE utilisateurs SET derniere_connexion = datetime('now') WHERE id = ?",
            (utilisateur_id,)
        )
        self.db.commit()

    def set_actif(self, utilisateur_id, actif):
        cursor = self.db.cursor()
        cursor.execute(
            "UPDATE utilisateurs SET actif = ? WHERE id = ?",
            (1 if actif else 0, utilisateur_id)
        )
        self.db.commit()

    # ------------------------------------------------------------------
    # DELETE
    # ------------------------------------------------------------------
    def delete(self, utilisateur_id):
        cursor = self.db.cursor()
        cursor.execute("DELETE FROM utilisateurs WHERE id = ?", (utilisateur_id,))
        self.db.commit()