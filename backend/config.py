import os
from dotenv import load_dotenv

basedir = os.path.abspath(os.path.dirname(__file__))
load_dotenv(os.path.join(basedir, '../.env'))

class Config:
    DATABASE = os.getenv("DATABASE", os.path.join(basedir, "app", "database", "database.db"))
    DEBUG = os.getenv("DEBUG", "False") == "true"
    
    SECRET_KEY = os.environ.get("SECRET_KEY")
    JWT_SECRET_KEY = os.environ.get("JWT_SECRET_KEY")

class DevConfig(Config):
    DEBUG = False # Plus pratique pour le développement

class ProdConfig(Config):
    DEBUG = False
    @property
    def SECRET_KEY(self):
        val = os.environ.get("SECRET_KEY")
        if not val:
            raise ValueError("SECRET_KEY doit être défini en production !")
        return val

class TestConfig(Config):
    DEBUG = False
    DATABASE = ":memory:"