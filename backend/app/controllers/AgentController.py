from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
import logging
from marshmallow import Schema, fields, validate, ValidationError, pre_load

from app.services.AgentService import AgentService
from app.services.UtilisateurService import UtilisateurService
from app.dao.AgentDao import AgentDaoSQLite
from app.dao.UtilisateurDao import UtilisateurDaoSQLite
from app.utils.decorators import role_required
from app.utils.validators import TELEPHONE_REGEX, NOM_REGEX, MAX_TELEPHONE_LEN, MAX_NOM_LEN,validate_password_strength

logger = logging.getLogger(__name__)


# ──────────────────────────────────────────────────────────────────
# SCHÉMAS DE VALIDATION
# ──────────────────────────────────────────────────────────────────
class AgentCreateSchema(Schema):
    identifiant = fields.Str(required=True, validate=validate.Length(min=2, max=50))
    email = fields.Email(required=True, validate=validate.Length(max=100))

    password = fields.Str(required=True, validate=[
        validate.Length(min=8, max=100),
        validate_password_strength
    ])

    # Réutilisation de NOM_REGEX : mêmes règles que côté validators.py,
    # bloque les noms composés uniquement de chiffres/symboles
    nom = fields.Str(required=True, validate=[
        validate.Length(min=1, max=MAX_NOM_LEN),
        validate.Regexp(NOM_REGEX.pattern, error="Format de nom invalide.")
    ])
    prenom = fields.Str(required=True, validate=[
        validate.Length(min=1, max=MAX_NOM_LEN),
        validate.Regexp(NOM_REGEX.pattern, error="Format de prénom invalide.")
    ])

    telephone = fields.Str(
        required=False,
        allow_none=True,
        validate=[
            validate.Length(max=MAX_TELEPHONE_LEN),
            validate.Regexp(TELEPHONE_REGEX.pattern, error="Format de téléphone invalide.")
        ]
    )
    service_id = fields.Int(required=False, allow_none=True)

    @pre_load
    def normaliser(self, data, **kwargs):
        # Même normalisation que UserRegisterSchema : évite les doublons
        # de compte dus à la casse de l'email
        data = dict(data)
        if isinstance(data.get('email'), str):
            data['email'] = data['email'].strip().lower()
        if isinstance(data.get('identifiant'), str):
            data['identifiant'] = data['identifiant'].strip()
        return data


class AgentUpdateSchema(Schema):
    nom = fields.Str(required=True, validate=[
        validate.Length(min=1, max=MAX_NOM_LEN),
        validate.Regexp(NOM_REGEX.pattern, error="Format de nom invalide.")
    ])
    prenom = fields.Str(required=True, validate=[
        validate.Length(min=1, max=MAX_NOM_LEN),
        validate.Regexp(NOM_REGEX.pattern, error="Format de prénom invalide.")
    ])
    telephone = fields.Str(
        required=False,
        allow_none=True,
        validate=[
            validate.Length(max=MAX_TELEPHONE_LEN),
            validate.Regexp(TELEPHONE_REGEX.pattern, error="Format de téléphone invalide.")
        ]
    )
    service_id = fields.Int(required=False, allow_none=True)


# ──────────────────────────────────────────────────────────────────
# CONTRÔLEUR
# ──────────────────────────────────────────────────────────────────
class AgentController:
    def __init__(self, agent_service: AgentService):
        self.blueprint = Blueprint('agents', __name__)
        self.service = agent_service
        self._register_routes()

    def _register_routes(self):
        self.blueprint.add_url_rule('/', view_func=self.create, methods=['POST'])
        self.blueprint.add_url_rule('/', view_func=self.list_agents, methods=['GET'])
        self.blueprint.add_url_rule('/<int:agent_id>', view_func=self.get_by_id, methods=['GET'])
        self.blueprint.add_url_rule('/<int:agent_id>', view_func=self.update, methods=['PUT'])
        self.blueprint.add_url_rule('/<int:agent_id>', view_func=self.delete, methods=['DELETE'])

    @jwt_required()
    @role_required('administrateur')
    def create(self):
        req_json = request.get_json(silent=True) or {}
        try:
            # load() valide ET désérialise en un seul appel — plus besoin
            # d'appeler validate() séparément avant, ça duplique le travail
            # et laissait une fenêtre où load() pouvait lever hors du try/except
            data = AgentCreateSchema().load(req_json)

            utilisateur, agent = self.service.creer_agent(
                identifiant=data['identifiant'].strip(),
                email=data['email'],  # déjà normalisé par pre_load
                mot_de_passe=data['password'],
                nom=data['nom'].strip(),
                prenom=data['prenom'].strip(),
                telephone=data.get('telephone'),
                service_id=data.get('service_id'),
            )
            return jsonify({
                "message": "Agent créé !",
                "agent": agent.to_dict(),
                "utilisateur": utilisateur.to_public_dict(),
            }), 201
        except ValidationError as e:
            return jsonify({"errors": e.messages}), 400
        except ValueError as e:
            return jsonify({"error": str(e)}), 400
        except Exception:
            # logger.exception : trace complète en log serveur, jamais
            # dans la réponse HTTP, et pas d'interpolation de req_json
            # (mot de passe en clair) dans le message de log
            logger.exception("Erreur interne lors de la création d'un agent")
            return jsonify({"error": "Erreur serveur."}), 500

    @jwt_required()
    @role_required('administrateur', 'agent')
    def list_agents(self):
        service_id = request.args.get('service_id', type=int)
        agents = self.service.obtenir_tous_les_agents(service_id=service_id)
        return jsonify([a.to_dict() for a in agents]), 200

    @jwt_required()
    @role_required('administrateur', 'agent')
    def get_by_id(self, agent_id):
        agent = self.service.obtenir_par_id(agent_id)
        if not agent:
            return jsonify({"error": "Agent introuvable."}), 404
        return jsonify(agent.to_dict()), 200

    @jwt_required()
    @role_required('administrateur')
    def update(self, agent_id):
        req_json = request.get_json(silent=True) or {}
        try:
            data = AgentUpdateSchema().load(req_json)

            agent = self.service.obtenir_par_id(agent_id)
            if not agent:
                return jsonify({"error": "Agent introuvable."}), 404

            agent.nom = data['nom'].strip()
            agent.prenom = data['prenom'].strip()
            agent.telephone = data.get('telephone')
            agent.service_id = data.get('service_id')

            agent_maj = self.service.modifier_agent(agent)
            return jsonify(agent_maj.to_dict()), 200
        except ValidationError as e:
            return jsonify({"errors": e.messages}), 400
        except ValueError as e:
            return jsonify({"error": str(e)}), 400
        except Exception:
            logger.exception("Erreur interne lors de la modification d'un agent")
            return jsonify({"error": "Erreur serveur."}), 500

    @jwt_required()
    @role_required('administrateur')
    def delete(self, agent_id):
        try:
            self.service.supprimer_agent(agent_id)
            return jsonify({"message": "Agent supprimé."}), 200
        except Exception:
            logger.exception("Erreur interne lors de la suppression d'un agent")
            return jsonify({"error": "Erreur serveur."}), 500


def get_controller():
    utilisateur_dao = UtilisateurDaoSQLite()
    utilisateur_service = UtilisateurService(utilisateur_dao)

    agent_dao = AgentDaoSQLite()
    agent_service = AgentService(agent_dao, utilisateur_service)

    return AgentController(agent_service)