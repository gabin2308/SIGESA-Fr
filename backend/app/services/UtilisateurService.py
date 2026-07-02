import bcrypt
from marshmallow import ValidationError
from app.dao.UtilisateurDAOInterface import UtilisateurDAOInterface
from app.models.Utilisateur import Utilisateur
from app.utils.validators import (
    EMAIL_REGEX, TELEPHONE_REGEX, validate_password_strength,
    MAX_NOM_LEN, MAX_TELEPHONE_LEN, MAX_EMAIL_LEN
)  # source unique de vérité

# Longueur max en octets acceptée par bcrypt : au-delà, troncature silencieuse
BCRYPT_MAX_BYTES = 72

# validators.py n'a pas de constante dédiée pour l'identifiant (spécifique
# à l'authentification, pas un champ générique comme nom/email/téléphone)
MAX_IDENTIFIANT_LEN = 50

# Hash bidon précalculé, utilisé pour égaliser le temps de réponse quand
# l'utilisateur n'existe pas (mitigation timing attack — voir verifier_identification)
_DUMMY_HASH = bcrypt.hashpw(b"dummy_password_for_timing", bcrypt.gensalt(rounds=12)).decode('utf-8')


class UtilisateurService:
    """
    Classe de service gérant la logique métier, la validation stricte des inputs
    et le hachage sécurisé de l'entité Utilisateur.
    """

    def __init__(self, utilisateur_dao: UtilisateurDAOInterface):
        self.dao = utilisateur_dao

    def _valider_donnees_utilisateur(self, utilisateur: Utilisateur) -> None:
        if not utilisateur.identifiant or not utilisateur.identifiant.strip():
            raise ValueError("L'identifiant ne peut pas être vide.")
        if len(utilisateur.identifiant) > MAX_IDENTIFIANT_LEN:
            raise ValueError(f"L'identifiant est trop long (maximum {MAX_IDENTIFIANT_LEN} caractères).")

        if not utilisateur.email or not EMAIL_REGEX.match(str(utilisateur.email).strip()):
            raise ValueError("Le format de l'adresse email est invalide.")
        if len(utilisateur.email) > MAX_EMAIL_LEN:
            raise ValueError(f"L'adresse email est trop longue (maximum {MAX_EMAIL_LEN} caractères).")

        tel_brut = getattr(utilisateur, 'telephone', None)
        if tel_brut and str(tel_brut).strip():
            tel_clean = str(tel_brut).replace(" ", "").replace("-", "").replace(".", "")
            if not TELEPHONE_REGEX.match(tel_clean):
                raise ValueError("Le format du numéro de téléphone est invalide (ex attendu: +33612345678 ou 0612345678).")
            if len(tel_clean) > MAX_TELEPHONE_LEN:
                raise ValueError(f"Le numéro de téléphone est trop long (maximum {MAX_TELEPHONE_LEN} caractères).")
            utilisateur.telephone = tel_clean

        if not utilisateur.role or not str(utilisateur.role).strip():
            raise ValueError("Le rôle de l'utilisateur est obligatoire.")

    def _valider_mot_de_passe(self, mot_de_passe_en_clair: str) -> None:
        """Validation centralisée du mot de passe, réutilisée à l'inscription
        et au changement de mot de passe — défense en profondeur, indépendante
        du schéma Marshmallow qui peut être contourné par un appel direct au service."""
        if not mot_de_passe_en_clair or not mot_de_passe_en_clair.strip():
            raise ValueError("Le mot de passe ne peut pas être vide.")
        if len(mot_de_passe_en_clair) < 8:
            raise ValueError("Le mot de passe doit contenir au moins 8 caractères pour être sécurisé.")
        if len(mot_de_passe_en_clair.encode('utf-8')) > BCRYPT_MAX_BYTES:
            raise ValueError("Le mot de passe est trop long (maximum 72 caractères).")

        # Même règle de complexité qu'au niveau Marshmallow (AuthController /
        # AgentController), appliquée ici aussi pour qu'un appel direct au
        # service — script, commande admin, futur endpoint — ne puisse pas
        # contourner la contrainte de complexité en sautant la couche schema.
        # validate_password_strength lève une ValidationError (Marshmallow) ;
        # on la convertit en ValueError pour rester cohérent avec le reste
        # de cette couche service.
        try:
            validate_password_strength(mot_de_passe_en_clair)
        except ValidationError as e:
            message = e.messages[0] if isinstance(e.messages, list) else str(e.messages)
            raise ValueError(message)

    # ------------------------------------------------------------------
    # LOGIQUE DE CRÉATION
    # ------------------------------------------------------------------
    def inscrire_utilisateur(self, utilisateur: Utilisateur, mot_de_passe_en_clair: str) -> Utilisateur:
        self._valider_donnees_utilisateur(utilisateur)
        self._valider_mot_de_passe(mot_de_passe_en_clair)

        if self.dao.exists_by_identifiant(utilisateur.identifiant):
            raise ValueError(f"L'identifiant '{utilisateur.identifiant}' est déjà utilisé.")

        if self.dao.exists_by_email(utilisateur.email):
            raise ValueError(f"L'adresse email '{utilisateur.email}' est déjà enregistrée.")

        sel = bcrypt.gensalt(rounds=12)
        mot_de_passe_hashe = bcrypt.hashpw(mot_de_passe_en_clair.encode('utf-8'), sel).decode('utf-8')
        utilisateur.mot_de_passe_hash = mot_de_passe_hashe

        return self.dao.create(utilisateur)

    # ------------------------------------------------------------------
    # LOGIQUE DE MISE À JOUR
    # ------------------------------------------------------------------
    def modifier_utilisateur(self, utilisateur: Utilisateur) -> Utilisateur:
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
    # AUTHENTIFICATION & COMPARAISON DE HASH
    # ------------------------------------------------------------------
    def verifier_identification(self, email: str, mot_de_passe_en_clair: str) -> Utilisateur | None:
        """Vérifie les accès. Temps de réponse constant que l'utilisateur existe
        ou non, pour empêcher l'énumération de comptes par mesure de latence."""
        utilisateur = self.dao.get_utilisateur_by_email(email)

        if not utilisateur or not utilisateur.mot_de_passe_hash:
            # bcrypt.checkpw est quand même exécuté contre un hash bidon :
            # le coût CPU est identique au cas "utilisateur trouvé", donc
            # le temps de réponse ne fuite plus l'existence du compte
            bcrypt.checkpw(mot_de_passe_en_clair.encode('utf-8'), _DUMMY_HASH.encode('utf-8'))
            return None

        est_valide = bcrypt.checkpw(
            mot_de_passe_en_clair.encode('utf-8'),
            utilisateur.mot_de_passe_hash.encode('utf-8')
        )
        return utilisateur if est_valide else None

    # ------------------------------------------------------------------
    # MODIFICATION DU MOT DE PASSE
    # ------------------------------------------------------------------
    def changer_mot_de_passe(self, utilisateur_id: int, nouveau_mot_de_passe_en_clair: str) -> None:
        self._valider_mot_de_passe(nouveau_mot_de_passe_en_clair)

        sel = bcrypt.gensalt(rounds=12)
        nouveau_hash = bcrypt.hashpw(nouveau_mot_de_passe_en_clair.encode('utf-8'), sel).decode('utf-8')

        self.dao.update_mot_de_passe(utilisateur_id, nouveau_hash)

    # ------------------------------------------------------------------
    # AUTRES MÉTHODES ACCESSEURS
    # ------------------------------------------------------------------
    def obtenir_par_id(self, utilisateur_id: int) -> Utilisateur | None:
        return self.dao.get_utilisateur_by_id(utilisateur_id)

    def obtenir_par_identifiant(self, identifiant: str) -> Utilisateur | None:
        return self.dao.get_utilisateur_by_identifiant(identifiant)

    def obtenir_par_email(self, email: str) -> Utilisateur | None:
        return self.dao.get_utilisateur_by_email(email)

    def obtenir_tous_les_utilisateurs(self, role: str | None = None, actif: bool | None = None) -> list[Utilisateur]:
        return self.dao.get_all_utilisateurs(role=role, actif=actif)

    def enregistrer_connexion(self, utilisateur_id: int) -> None:
        self.dao.update_derniere_connexion(utilisateur_id)

    def modifier_statut_actif(self, utilisateur_id: int, actif: bool) -> None:
        self.dao.set_actif(utilisateur_id, actif)

    def supprimer_utilisateur(self, utilisateur_id: int) -> None:
        self.dao.delete(utilisateur_id)