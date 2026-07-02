from app.database.initdb import get_db
from app.models.Agent import Agent
from app.dao.AgentDAOInterface import AgentDAOInterface


class AgentDaoSQLite(AgentDAOInterface):
    def __init__(self, db=None):
        self._db_override = db

    @property
    def db(self):
        """Récupère la connexion à chaque appel pour éviter d'utiliser une connexion fermée."""
        return self._db_override or get_db()

    # ------------------------------------------------------------------
    # CREATE
    # ------------------------------------------------------------------
    def create(self, agent):
        cursor = self.db.cursor()
        cursor.execute(
            """
            INSERT INTO agents (user_id, nom, prenom, telephone, service_id)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                agent.user_id,
                agent.nom,
                agent.prenom,
                agent.telephone,
                agent.service_id,
            )
        )
        self.db.commit()
        agent.id = cursor.lastrowid
        return agent

    # ------------------------------------------------------------------
    # READ
    # ------------------------------------------------------------------
    def get_agent_by_id(self, agent_id):
        cursor = self.db.cursor()
        cursor.execute("SELECT * FROM agents WHERE id = ?", (agent_id,))
        row = cursor.fetchone()
        return Agent(dict(row)) if row else None

    def get_agent_by_user_id(self, user_id):
        cursor = self.db.cursor()
        cursor.execute("SELECT * FROM agents WHERE user_id = ?", (user_id,))
        row = cursor.fetchone()
        return Agent(dict(row)) if row else None

    def get_all_agents(self, service_id=None):
        query = "SELECT * FROM agents WHERE 1=1"
        params = []

        if service_id is not None:
            query += " AND service_id = ?"
            params.append(service_id)

        query += " ORDER BY date_creation DESC"

        cursor = self.db.cursor()
        cursor.execute(query, params)
        rows = cursor.fetchall()
        return [Agent(dict(row)) for row in rows]

    def exists_by_user_id(self, user_id):
        cursor = self.db.cursor()
        cursor.execute("SELECT 1 FROM agents WHERE user_id = ?", (user_id,))
        return cursor.fetchone() is not None

    # ------------------------------------------------------------------
    # UPDATE
    # ------------------------------------------------------------------
    def update(self, agent):
        cursor = self.db.cursor()
        cursor.execute(
            """
            UPDATE agents
            SET nom = ?, prenom = ?, telephone = ?, service_id = ?
            WHERE id = ?
            """,
            (
                agent.nom,
                agent.prenom,
                agent.telephone,
                agent.service_id,
                agent.id,
            )
        )
        self.db.commit()
        return agent

    # ------------------------------------------------------------------
    # DELETE
    # ------------------------------------------------------------------
    def delete(self, agent_id):
        cursor = self.db.cursor()
        cursor.execute("DELETE FROM agents WHERE id = ?", (agent_id,))
        self.db.commit()