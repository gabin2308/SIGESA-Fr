import os
import glob
import importlib
from flask import current_app

def register_all(app, url_prefix="/api"):
    folder = os.path.dirname(__file__)
    files  = glob.glob(os.path.join(folder, "*.py"))

    for f in files:
        module_name = os.path.basename(f)[:-3]
        if module_name.startswith("_"):
            continue

        # Import dynamique du module
        module = importlib.import_module(f"app.controllers.{module_name}")

        # On cherche maintenant la fonction 'get_controller' au lieu de l'objet 'ctrl'
        if hasattr(module, "get_controller"):
            # On exécute la fonction pour obtenir l'instance
            # On le fait à l'intérieur du contexte de l'application
            with app.app_context():
                instance = module.get_controller()
                
                # Enregistrement du blueprint récupéré depuis l'instance
                name   = instance.blueprint.name
                prefix = f"{url_prefix}/{name}"
                app.register_blueprint(instance.blueprint, url_prefix=prefix)
                print(f"[OK] Blueprint '{name}' enregistré sur {prefix}")