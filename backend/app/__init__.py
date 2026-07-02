from flask import Flask, g
from config import Config
from app.controllers import register_all
from app.database.initdb import init_db
from flask_jwt_extended import JWTManager
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

# Initialisation des extensions en dehors de la factory
limiter = Limiter(key_func=get_remote_address, default_limits=["200 per day", "50 per hour"])
jwt = JWTManager()


def create_app():
    app = Flask(__name__, static_url_path='/static')

    # 1. Configuration sécurisée
    # La classe Config gère désormais le chargement du .env via python-dotenv
    app.config.from_object(Config)

    app.config["JWT_TOKEN_LOCATION"] = ["cookies"]
    app.config["JWT_COOKIE_SECURE"] = not app.config.get("DEBUG", False)  # True en prod (HTTPS), False en dev local
    app.config["JWT_ACCESS_COOKIE_PATH"] = "/"
    app.config["JWT_COOKIE_CSRF_PROTECT"] = True  # Très recommandé pour le niveau de sécurité A02:2021

    # CORRECTION SÉCURITÉ : Ne jamais mettre de clé par défaut.
    # Si elle est absente, l'app doit échouer au démarrage pour éviter une fuite.
    if not app.config.get("JWT_SECRET_KEY"):
        raise RuntimeError("La configuration 'JWT_SECRET_KEY' est manquante. Vérifiez votre fichier .env.")

    # 2. Initialisation des extensions
    jwt.init_app(app)
    limiter.init_app(app)

    # 3. Initialisation de la BDD
    init_db(app)

    # 4. Enregistrement des contrôleurs
    register_all(app)

    # 5. Gestion automatique de la fermeture de la BDD
    @app.teardown_appcontext
    def close_db(error):
        db = g.pop('db', None)
        if db is not None:
            db.close()

    # 6. Debug info uniquement si activé dans Config
    if app.config.get("DEBUG"):
        with app.app_context():
            print("\n--- ROUTES ENREGISTRÉES ---")
            for rule in app.url_map.iter_rules():
                print(f"Route : {rule.rule:30s} | Endpoint : {rule.endpoint}")
            print("---------------------------\n")

    return app