import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

class Config:
    # Chemin absolu → évite les surprises selon d'où tu lances l'app (racine, tests, etc.)
    DATABASE = os.path.join(BASE_DIR, "app", "database", "database.db")
    DEBUG = False
    SECRET_KEY = os.environ.get("SECRET_KEY", "change-moi-en-prod")


class DevConfig(Config):
    DEBUG = False


class ProdConfig(Config):
    DEBUG = False
    SECRET_KEY = os.environ.get("SECRET_KEY")  # obligatoire en prod, pas de fallback


class TestConfig(Config):
    DEBUG = False
    DATABASE = ":memory:"  # ou un fichier temporaire pour les tests