from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from app.utils.decorators import role_required
from app.models.Administrateur import Administrateur
import logging

logger = logging.getLogger(__name__)

class AdminController:
    def __init__(self, admin_service):
        self.blueprint = Blueprint('admin', __name__)
        self.service = admin_service
        self._register_routes()

    def _register_routes(self):
        # Route protégée par JWT et rôle 'administrateur'
        self.blueprint.add_url_rule('/profile', view_func=self.get_my_profile, methods=['GET'])
        # self.blueprint.add_url_rule('/bootstrap', view_func=self.bootstrap_admin, methods=['POST'])
        # Exemple de route pour créer un agent (celle qui vous posait problème)
        # self.blueprint.add_url_rule('/agents', view_func=self.create_agent, methods=['POST'])

    @jwt_required()
    @role_required('administrateur')
    def get_my_profile(self):
        """Exemple de route accessible uniquement aux admins"""
        try:
            # Vous pouvez récupérer l'ID de l'admin depuis le token
            # et appeler self.service.obtenir_par_id(admin_id)
            return jsonify({"message": "Bienvenue administrateur"})
        except Exception as e:
            logger.error(f"Erreur accès profil admin: {str(e)}")
            return jsonify({"error": "Erreur serveur"}), 500

    # def bootstrap_admin(self):
    #     # Vérification de sécurité : on ne crée l'admin que si la table est vide
    #     # (Hypothèse : vous avez une méthode get_all_admins() dans votre DAO)
    #     if len(self.service.dao.get_all_admins()) > 0:
    #         return jsonify({"error": "Un administrateur existe déjà."}), 403

    #     req_json = request.get_json()
    #     try:
    #         # Appel au service pour créer l'admin
    #         admin = self.service.initialiser_admin(
    #             req_json['identifiant'],
    #             req_json['email'],
    #             req_json['password'],
    #             req_json['nom'],
    #             req_json['prenom'],
    #             req_json.get('telephone')
    #         )
    #         return jsonify({"message": "Administrateur initial créé avec succès !"}), 201
    #     except Exception as e:
    #         return jsonify({"error": str(e)}), 400
        
# Pour instancier proprement dans app/__init__.py ou run.py
def get_controller():
    # Ici, vous injecteriez vos instances de DAO et Service créées précédemment
    from app.dao.AdministrateurDAO import AdministrateurDaoSQLite
    from app.services.AdministrateurService import AdministrateurService
    from app.services.UtilisateurService import UtilisateurService
    from app.dao.UtilisateurDao import UtilisateurDaoSQLite
    
    admin_dao = AdministrateurDaoSQLite()
    user_dao = UtilisateurDaoSQLite()
    user_service = UtilisateurService(user_dao)
    
    admin_service = AdministrateurService(admin_dao, user_service)
    return AdminController(admin_service)