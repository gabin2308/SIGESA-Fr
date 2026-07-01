import re
from app.dao.UtilisateurDAOInterface import UtilisateurDAOInterface
from app.models.Utilisateur import Utilisateur

# Expressions régulières robustes (Recommandation Herozion : Input Validation)
# Rejette les caractères point finaux erronés et limite l'extension à 2+ caractères
EMAIL_REGEX = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
# Accepte les formats internationaux et locaux (ex: +33612345678, 0612345678, 00237...)
TELEPHONE_REGEX = r"^\+?[0-9]{9,15}$"


class UtilisateurService:
    """
    Classe de service gérant la logique métier et la sécurité de l'entité Utilisateur.
    Elle dépend uniquement de l'interface UtilisateurDAOInterface.
    """

    def __init__(self, utilisateur_dao: UtilisateurDAOInterface):
        """Configuration par injection de dépendance."""
        self.dao = utilisateur_dao

    def _valider_donnees_utilisateur(self, utilisateur: Utilisateur) -> None:
        """
        Méthode interne privée pour valider les formats et contraintes de taille
        sur les champs sensibles (Recommandation Herozion).
        """
        # 1. Validation de l'identifiant
        if not utilisateur.identifiant or not utilisateur.identifiant.strip():
            raise ValueError("L'identifiant ne peut pas être vide.")
        if len(utilisateur.identifiant) > 50:
            raise ValueError("L'identifiant est trop long (maximum 50 caractères).")

        # 2. Validation de l'email
        if not utilisateur.email or not re.match(EMAIL_REGEX, str(utilisateur.email).strip()):
            raise ValueError("Le format de l'adresse email est invalide.")
        if len(utilisateur.email) > 100:
            raise ValueError("L'adresse email est trop longue (maximum 100 caractères).")

        # 3. Validation sécurisée et tolérante du téléphone
        tel_brut = getattr(utilisateur, 'telephone', None)
        if tel_brut and str(tel_brut).strip():
            # Nettoyage sécurisé des caractères de séparation visuelle
            tel_clean = str(tel_brut).replace(" ", "").replace("-", "").replace(".", "")
            if not re.match(TELEPHONE_REGEX, tel_clean):
                raise ValueError("Le format du numéro de téléphone est invalide (ex attendu: +33612345678 ou 0612345678).")
            if len(tel_clean) > 20:
                raise ValueError("Le numéro de téléphone est trop long (maximum 20 caractères).")

        # 4. Validation du rôle
        if not utilisateur.role or not str(utilisateur.role).strip():
            raise ValueError("Le rôle de l'utilisateur est obligatoire.")

    # ------------------------------------------------------------------
    # LOGIQUE DE CRÉATION
    # ------------------------------------------------------------------
    def inscrire_utilisateur(self, utilisateur: Utilisateur) -> Utilisateur:
        """Valide les données, formats, tailles (tél inclus) et crée l'utilisateur."""
        self._valider_donnees_utilisateur(utilisateur)

        if self.dao.exists_by_identifiant(utilisateur.identifiant):
            raise ValueError(f"L'identifiant '{utilisateur.identifiant}' est déjà utilisé.")

        if self.dao.exists_by_email(utilisateur.email):
            raise ValueError(f"L'adresse email '{utilisateur.email}' est déjà enregistrée.")

        return self.dao.create(utilisateur)

    # ------------------------------------------------------------------
    # LOGIQUE DE MISE À JOUR
    # ------------------------------------------------------------------
    def modifier_utilisateur(self, utilisateur: Utilisateur) -> Utilisateur:
        """Met à jour le profil après validations strictes."""
        self._valider_donnees_utilisateur(utilisateur)

        actuel = self.dao.get_utilisateur_by_id(utilisateur.id)
        if not actuel:
            raise ValueError("Utilisateur introuvable.")

        if utilisateur.identifiant != actuel.identifiant and self.dao.exists_by_identifiant(utilisateur.identifiant):
            raise ValueError("Ce nouvel identifiant est déjà pris.")

        if utilisateur.email != actuel.email and self.dao.exists_by_email(utilisateur.email):
            raise ValueError("Cette nouvelle adresse email est déjà utilisée.")

        return self.dao.update(utilisateur)

    # ------------------------------------------------------------------
    # AUTRES MÉTHODES
    # ------------------------------------------------------------------
    def obtenir_par_id(self, utilisateur_id: int) -> Utilisateur | None:
        return self.dao.get_utilisateur_by_id(utilisateur_id)

    def obtenir_par_identifiant(self, identifiant: str) -> Utilisateur | None:
        return self.dao.get_utilisateur_by_identifiant(identifiant)

    def obtenir_par_email(self, email: str) -> Utilisateur | None:
        return self.dao.get_utilisateur_by_email(email)

    def obtenir_tous_les_utilisateurs(self, role: str | None = None, actif: bool | None = None) -> list[Utilisateur]:
        return self.dao.get_all_utilisateurs(role=role, actif=actif)

    def changer_mot_de_passe(self, utilisateur_id: int, nouveau_mot_de_passe_hash: str) -> None:
        if not nouveau_mot_de_passe_hash or not nouveau_mot_de_passe_hash.strip():
            raise ValueError("Le hash du mot de passe ne peut pas être vide.")
        if len(nouveau_mot_de_passe_hash) > 255:
            raise ValueError("Le hash fourni dépasse la taille maximale autorisée.")
        self.dao.update_mot_de_passe(utilisateur_id, nouveau_mot_de_passe_hash)

    def enregistrer_connexion(self, utilisateur_id: int) -> None:
        self.dao.update_derniere_connexion(utilisateur_id)

    def modifier_statut_actif(self, utilisateur_id: int, actif: bool) -> None:
        self.dao.set_actif(utilisateur_id, actif)

    def supprimer_utilisateur(self, utilisateur_id: int) -> None:
        self.dao.delete(utilisateur_id)