from functools import wraps
from flask import jsonify
from flask_jwt_extended import get_jwt, verify_jwt_in_request


def role_required(*roles_autorises):
    """
    Autorise l'accès si le rôle du JWT fait partie des rôles passés
    en argument.

        @role_required('administrateur')
        @role_required('administrateur', 'agent')
    """
    def wrapper(fn):
        @wraps(fn)
        def decorator(*args, **kwargs):
            verify_jwt_in_request()
            claims = get_jwt()
            if claims.get("role") not in roles_autorises:
                return jsonify({"error": "Accès interdit : rôle insuffisant"}), 403
            return fn(*args, **kwargs)
        return decorator
    return wrapper