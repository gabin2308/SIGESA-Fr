from flask import Flask
from config import Config   
def create_app(config_name="development"):
    app = Flask(__name__)
    app.config.from_object(Config)

    from app.database.initdb import init_db
    init_db(app)

    # register_all() pour tes blueprints...

    return app