from app.database.initdb import get_db
from app.models.Administrateur import Administrateur
from app.dao.AdministrateurDAOInterface import AdministrateurDAOInterface

class AdministrateurDaoSQLite(AdministrateurDAOInterface):
    def __init__(self, db=None):
        self._db_override = db

    @property
    def db(self):
        return self._db_override or get_db()

    # ------------------------------------------------------------------
    # CREATE
    # ------------------------------------------------------------------
    def create(self, admin):
        cursor = self.db.cursor()
        try:
            cursor.execute(
                """
                INSERT INTO administrateurs (user_id, nom, prenom, telephone)
                VALUES (?, ?, ?, ?)
                """,
                (admin.user_id, admin.nom, admin.prenom, admin.telephone)
            )
            self.db.commit()
            admin.id = cursor.lastrowid
            return admin
        finally:
            cursor.close()

    # ------------------------------------------------------------------
    # READ
    # ------------------------------------------------------------------
    def get_admin_by_id(self, admin_id):
        cursor = self.db.cursor()
        try:
            cursor.execute("SELECT * FROM administrateurs WHERE id = ?", (admin_id,))
            row = cursor.fetchone()
            return Administrateur(dict(row)) if row else None
        finally:
            cursor.close()

    def get_admin_by_user_id(self, user_id):
        cursor = self.db.cursor()
        try:
            cursor.execute("SELECT * FROM administrateurs WHERE user_id = ?", (user_id,))
            row = cursor.fetchone()
            return Administrateur(dict(row)) if row else None
        finally:
            cursor.close()

    # ------------------------------------------------------------------
    # UPDATE
    # ------------------------------------------------------------------
    def update(self, admin):
        cursor = self.db.cursor()
        try:
            cursor.execute(
                """
                UPDATE administrateurs
                SET nom = ?, prenom = ?, telephone = ?
                WHERE id = ?
                """,
                (admin.nom, admin.prenom, admin.telephone, admin.id)
            )
            self.db.commit()
            return admin
        finally:
            cursor.close()

    # ------------------------------------------------------------------
    # DELETE
    # ------------------------------------------------------------------
    def delete(self, admin_id):
        cursor = self.db.cursor()
        try:
            cursor.execute("DELETE FROM administrateurs WHERE id = ?", (admin_id,))
            self.db.commit()
        finally:
            cursor.close()

    def get_all_admins(self):
        """Récupère la liste de tous les administrateurs."""
        cursor = self.db.cursor()
        cursor.execute("SELECT * FROM administrateurs")
        rows = cursor.fetchall()
        
        # Transformation des résultats en objets Administrateur
        # Adaptez selon la structure de votre classe Administrateur
        admins = []
        for row in rows:
            # Exemple : si votre modèle prend un dictionnaire ou des paramètres nommés
            admins.append(Administrateur(dict(row)))
        return admins