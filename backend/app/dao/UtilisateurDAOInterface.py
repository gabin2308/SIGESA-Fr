from abc import ABC, abstractmethod
from app.models.Utilisateur import Utilisateur


class UtilisateurDAOInterface(ABC):
    """
    Interface définissant le contrat d'accès aux données pour l'entité Utilisateur.
    Toute implémentation concrète (SQLite, MySQL, Mock) doit hériter de cette classe
    et implémenter l'ensemble de ses méthodes.
    """

    # ------------------------------------------------------------------
    # CREATE
    # ------------------------------------------------------------------
    @abstractmethod
    def create(self, utilisateur: Utilisateur) -> Utilisateur:
        """Insère un nouvel utilisateur dans le système de stockage et lui assigne un ID."""
        pass

    # ------------------------------------------------------------------
    # READ
    # ------------------------------------------------------------------
    @abstractmethod
    def get_utilisateur_by_id(self, utilisateur_id: int) -> Utilisateur | None:
        """Récupère un utilisateur par son identifiant unique numérique."""
        pass

    @abstractmethod
    def get_utilisateur_by_identifiant(self, identifiant: str) -> Utilisateur | None:
        """Récupère un utilisateur par son pseudonyme / identifiant de connexion."""
        pass

    @abstractmethod
    def get_utilisateur_by_email(self, email: str) -> Utilisateur | None:
        """Récupère un utilisateur par son adresse email."""
        pass

    @abstractmethod
    def get_all_utilisateurs(self, role: str | None = None, actif: bool | None = None) -> list[Utilisateur]:
        """Récupère la liste de tous les utilisateurs filtrée par rôle et/ou statut actif."""
        pass

    @abstractmethod
    def exists_by_identifiant(self, identifiant: str) -> bool:
        """Vérifie si un identifiant est déjà utilisé dans le système."""
        pass

    @abstractmethod
    def exists_by_email(self, email: str) -> bool:
        """Vérifie si un email est déjà enregistré dans le système."""
        pass

    # ------------------------------------------------------------------
    # UPDATE
    # ------------------------------------------------------------------
    @abstractmethod
    def update(self, utilisateur: Utilisateur) -> Utilisateur:
        """Met à jour les informations de base d'un utilisateur existant."""
        pass

    @abstractmethod
    def update_mot_de_passe(self, utilisateur_id: int, mot_de_passe_hash: str) -> None:
        """Modifie uniquement le hash du mot de passe d'un utilisateur."""
        pass

    @abstractmethod
    def update_derniere_connexion(self, utilisateur_id: int) -> None:
        """Enregistre l'horodatage de la connexion actuelle de l'utilisateur."""
        pass

    @abstractmethod
    def set_actif(self, utilisateur_id: int, actif: bool) -> None:
        """Active ou désactive le compte d'un utilisateur."""
        pass

    # ------------------------------------------------------------------
    # DELETE
    # ------------------------------------------------------------------
    @abstractmethod
    def delete(self, utilisateur_id: int) -> None:
        """Supprime définitivement un utilisateur du système de stockage."""
        pass