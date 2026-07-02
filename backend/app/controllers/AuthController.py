from flask import Blueprint, request, jsonify, make_response
from flask_jwt_extended import (
    create_access_token, jwt_required, get_jwt_identity,
    unset_jwt_cookies, set_access_cookies
)
import logging
from marshmallow import Schema, fields, validate, ValidationError, pre_load
from app.services.UtilisateurService import UtilisateurService
from app.models.Utilisateur import Utilisateur
from app.dao.UtilisateurDao import UtilisateurDaoSQLite
from app.utils.decorators import role_required
from app.utils.validators import TELEPHONE_REGEX, MAX_TELEPHONE_LEN, validate_password_strength
from app import limiter

logger = logging.getLogger(__name__)


# ──────────────────────────────────────────────────────────────────
# SCHÉMAS
# ──────────────────────────────────────────────────────────────────
class UserRegisterSchema(Schema):
    identifiant = fields.Str(required=True, validate=[
        validate.Length(min=2, max=50),
        validate.Regexp(r'^[a-zA-Z0-9_]+$', error="Caractères invalides dans l'identifiant")
    ])

    email = fields.Email(required=True, validate=validate.Length(max=100))

    password = fields.Str(required=True, validate=[
        validate.Length(min=8, max=100),
        validate_password_strength
    ])

    # Réutilisation de la regex centralisée de validators.py au lieu d'une
    # règle divergente définie ici — une seule source de vérité pour "téléphone valide"
    telephone = fields.Str(
        required=False,
        allow_none=True,
        validate=[
            validate.Length(max=MAX_TELEPHONE_LEN),
            validate.Regexp(TELEPHONE_REGEX, error="Format de téléphone invalide")
        ]
    )

    @pre_load
    def normaliser(self, data, **kwargs):
        # Normalisation AVANT validation : évite les doublons de compte
        # dus à la casse (A@ex.com vs a@ex.com) et les espaces parasites
        data = dict(data)
        if isinstance(data.get('email'), str):
            data['email'] = data['email'].strip().lower()
        if isinstance(data.get('identifiant'), str):
            data['identifiant'] = data['identifiant'].strip()
        return data


class UserLoginSchema(Schema):
    email = fields.Email(required=True, validate=validate.Length(max=100))
    password = fields.Str(required=True, validate=validate.Length(max=100))

    @pre_load
    def normaliser(self, data, **kwargs):
        data = dict(data)
        if isinstance(data.get('email'), str):
            data['email'] = data['email'].strip().lower()
        return data


# ──────────────────────────────────────────────────────────────────
# CONTRÔLEUR
# ──────────────────────────────────────────────────────────────────
class AuthController:
    def __init__(self, utilisateur_service):
        self.blueprint = Blueprint('auth', __name__)
        self.us = utilisateur_service
        self._register_routes()

    def _register_routes(self):
        self.blueprint.add_url_rule('/register', view_func=self.register, methods=['POST'])
        self.blueprint.add_url_rule('/login', view_func=self.login, methods=['POST'])
        self.blueprint.add_url_rule('/me', view_func=self.me, methods=['GET'])
        self.blueprint.add_url_rule('/logout', view_func=self.logout, methods=['POST'])

    @limiter.limit("5 per minute")
    def register(self):
        req_json = request.get_json(silent=True) or {}
        try:
            data = UserRegisterSchema().load(req_json)
            nouvel_user = Utilisateur({
                "identifiant": data['identifiant'],
                "email": data['email'],
                "role": "etudiant",  # rôle imposé côté serveur, jamais depuis le payload
            })
            if data.get('telephone'):
                nouvel_user.telephone = data['telephone'].strip()

            user_cree = self.us.inscrire_utilisateur(nouvel_user, data['password'])
            return jsonify({"message": "Utilisateur créé !", "user": user_cree.to_public_dict()}), 201

        except ValidationError as e:
            return jsonify({"errors": e.messages}), 400
        except ValueError as e:
            return jsonify({"error": str(e)}), 400
        except Exception:
            logger.exception("Erreur interne lors de l'inscription")  # trace complète en log serveur uniquement
            return jsonify({"error": "Une erreur interne est survenue."}), 500

    @limiter.limit("5 per minute")
    def login(self):
        req_json = request.get_json(silent=True) or {}
        try:
            data = UserLoginSchema().load(req_json)
            user = self.us.verifier_identification(data['email'], data['password'])
            if not user:
                return jsonify({"error": "Identifiants invalides."}), 401

            token = create_access_token(
                identity=str(user.id), additional_claims={"role": user.role}
            )
            self.us.enregistrer_connexion(user.id)

            response = jsonify({"message": "Connexion réussie"})
            set_access_cookies(response, token)
            return response, 200

        except ValidationError as e:
            return jsonify({"errors": e.messages}), 400
        except Exception:
            # Ne jamais logger l'objet exception brut ni le contenu de req_json :
            # risque de fuite d'email/mot de passe en clair dans les logs
            logger.exception("Erreur serveur lors du login")
            return jsonify({"error": "Erreur interne du serveur."}), 500

    @jwt_required()
    def logout(self):
        response = make_response(jsonify({"message": "Déconnexion effectuée"}))
        unset_jwt_cookies(response)
        return response, 200

    @jwt_required()
    def me(self):
        user_id = get_jwt_identity()
        try:
            user = self.us.obtenir_par_id(int(user_id))
        except (TypeError, ValueError):
            # Identity JWT corrompue ou de format inattendu → 401 propre, pas de 500
            return jsonify({"error": "Session invalide."}), 401

        if not user:
            return jsonify({"error": "Non trouvé"}), 404
        return jsonify(user.to_public_dict())


def get_controller():
    dao = UtilisateurDaoSQLite()
    service = UtilisateurService(dao)
    return AuthController(service)