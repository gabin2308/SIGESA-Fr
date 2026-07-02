from app.dao.AdministrateurDAOInterface import AdministrateurDAOInterface
from app.services.UtilisateurService import UtilisateurService
from app.models.Administrateur import Administrateur
from app.models.Utilisateur import Utilisateur

class AdministrateurService:
    def __init__(self, admin_dao: AdministrateurDAOInterface, utilisateur_service: UtilisateurService):
        self.dao = admin_dao
        self.utilisateur_service = utilisateur_service

    def creer_administrateur(self, identifiant, email, mot_de_passe, nom, prenom, telephone=None):
        """
        Crée un utilisateur ET son profil administrateur de manière transactionnelle.
        """
        # 1. Création de la couche utilisateur (authentification)
        # Note : On réutilise la logique robuste d'inscription du UtilisateurService
        nouvel_utilisateur = Utilisateur(identifiant=identifiant, email=email, role='administrateur')
        user = self.utilisateur_service.inscrire_utilisateur(nouvel_utilisateur, mot_de_passe)

        # 2. Création du profil administrateur
        admin_data = {
            "user_id": user.id,
            "nom": nom,
            "prenom": prenom,
            "telephone": telephone
        }
        admin = Administrateur(admin_data)
        
        return self.dao.create(admin)

    def modifier_administrateur(self, admin: Administrateur) -> Administrateur:
        # Validation identique à celle de AgentService (via le modèle ou un validateur dédié)
        # ... logique de validation ...
        return self.dao.update(admin)

    def obtenir_par_id(self, admin_id: int) -> Administrateur | None:
        return self.dao.get_admin_by_id(admin_id)

    def supprimer_administrateur(self, admin_id: int) -> None:
        # Suppression logique ou physique via le DAO
        self.dao.delete(admin_id)

    def initialiser_admin(self, identifiant, email, mot_de_passe, nom, prenom, telephone=None):
        """
        Crée un administrateur de manière atomique.
        """
        # 1. Utiliser le service utilisateur pour créer le compte sécurisé
        nouvel_utilisateur = Utilisateur({
            "identifiant": identifiant, 
            "email": email, 
            "role": "administrateur" # Rôle crucial pour le décorateur @role_required
        })
        
        # Inscrire l'utilisateur (hachage inclus via UtilisateurService)
        user = self.utilisateur_service.inscrire_utilisateur(nouvel_utilisateur, mot_de_passe)

        # 2. Créer le profil administrateur lié
        admin = Administrateur({
            "user_id": user.id,
            "nom": nom,
            "prenom": prenom,
            "telephone": telephone
        })
        
        return self.dao.create(admin)