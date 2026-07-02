import logging
from app.models.Agent import Agent
from app.dao.AgentDAOInterface import AgentDAOInterface
from app.services.UtilisateurService import UtilisateurService
from app.models.Utilisateur import Utilisateur
from app.utils.validators import NOM_REGEX, TELEPHONE_REGEX, MAX_NOM_LEN, MAX_TELEPHONE_LEN

logger = logging.getLogger(__name__)


class AgentService:
    """
    Service métier pour les agents.
    Ne gère PAS le hachage de mot de passe ni la validation d'email/téléphone
    du COMPTE utilisateur : c'est la responsabilité de UtilisateurService,
    réutilisée ici par composition pour éviter toute duplication de la
    logique de sécurité (hachage bcrypt rounds=12, regex email/téléphone, etc.).

    En revanche, nom/prenom/telephone sont des champs propres au profil Agent
    (pas au compte Utilisateur) : ce service est donc responsable de leur
    validation, en défense en profondeur par rapport au schéma Marshmallow
    du contrôleur qui peut être contourné par un appel direct au service.
    """

    def __init__(self, agent_dao: AgentDAOInterface, utilisateur_service: UtilisateurService):
        self.agent_dao = agent_dao
        self.us = utilisateur_service  # même nom de champ que dans ton UtilisateurController

    # ------------------------------------------------------------------
    # VALIDATION
    # ------------------------------------------------------------------
    def _valider_donnees_agent(self, nom, prenom, telephone=None):
        if not nom or not str(nom).strip():
            raise ValueError("Le nom de l'agent ne peut pas être vide.")
        nom = str(nom).strip()
        if len(nom) > MAX_NOM_LEN or not NOM_REGEX.fullmatch(nom):
            raise ValueError("Le format du nom est invalide.")

        if not prenom or not str(prenom).strip():
            raise ValueError("Le prénom de l'agent ne peut pas être vide.")
        prenom = str(prenom).strip()
        if len(prenom) > MAX_NOM_LEN or not NOM_REGEX.fullmatch(prenom):
            raise ValueError("Le format du prénom est invalide.")

        tel_clean = None
        if telephone and str(telephone).strip():
            tel_clean = str(telephone).replace(" ", "").replace("-", "").replace(".", "")
            if len(tel_clean) > MAX_TELEPHONE_LEN or not TELEPHONE_REGEX.fullmatch(tel_clean):
                raise ValueError("Le format du numéro de téléphone est invalide.")

        return nom, prenom, tel_clean

    # ------------------------------------------------------------------
    # CRÉATION
    # ------------------------------------------------------------------
    def creer_agent(self, identifiant, email, mot_de_passe, nom, prenom, telephone=None, service_id=None):
        """
        Crée le compte utilisateur (role='agent') via UtilisateurService,
        puis le profil agent associé. Rollback applicatif si l'étape 2 échoue.
        """
        nom, prenom, telephone = self._valider_donnees_agent(nom, prenom, telephone)

        # ── 1. Création du compte utilisateur (validations + hash délégués) ──
        nouvel_utilisateur = Utilisateur({
            "identifiant": identifiant,
            "email": email,
            "role": "agent",
            "actif": 1,
        })
        utilisateur_cree = self.us.inscrire_utilisateur(nouvel_utilisateur, mot_de_passe)

        # ── 2. Création du profil agent, avec rollback manuel si échec ──
        try:
            nouvel_agent = Agent({
                "user_id": utilisateur_cree.id,
                "nom": nom,
                "prenom": prenom,
                "telephone": telephone,
                "service_id": service_id,
            })
            agent_cree = self.agent_dao.create(nouvel_agent)
        except Exception:
            logger.exception(
                "Échec création profil agent, rollback utilisateur id=%s", utilisateur_cree.id
            )
            try:
                self.us.supprimer_utilisateur(utilisateur_cree.id)
            except Exception:
                # Le rollback lui-même a échoué : on log ce cas séparément
                # pour ne pas perdre la trace de l'utilisateur orphelin,
                # mais on continue à propager l'exception d'origine ci-dessous
                logger.exception(
                    "Rollback échoué : utilisateur id=%s orphelin, intervention manuelle requise",
                    utilisateur_cree.id
                )
            raise

        return utilisateur_cree, agent_cree

    # ------------------------------------------------------------------
    # LECTURE
    # ------------------------------------------------------------------
    def obtenir_par_id(self, agent_id):
        return self.agent_dao.get_agent_by_id(agent_id)

    def obtenir_par_user_id(self, user_id):
        return self.agent_dao.get_agent_by_user_id(user_id)

    def obtenir_tous_les_agents(self, service_id=None):
        return self.agent_dao.get_all_agents(service_id=service_id)

    # ------------------------------------------------------------------
    # MISE À JOUR
    # ------------------------------------------------------------------
    def modifier_agent(self, agent):
        actuel = self.agent_dao.get_agent_by_id(agent.id)
        if not actuel:
            raise ValueError("Agent introuvable.")

        nom, prenom, telephone = self._valider_donnees_agent(agent.nom, agent.prenom, agent.telephone)
        agent.nom = nom
        agent.prenom = prenom
        agent.telephone = telephone

        return self.agent_dao.update(agent)

    # ------------------------------------------------------------------
    # SUPPRESSION
    # ------------------------------------------------------------------
    def supprimer_agent(self, agent_id):
        """
        Supprime uniquement le profil agent. Le compte utilisateur associé
        n'est PAS supprimé automatiquement : c'est une décision métier
        distincte (désactiver l'accès vs. supprimer le profil métier).
        Utilise self.us.modifier_statut_actif(user_id, False) si besoin.
        """
        self.agent_dao.delete(agent_id)