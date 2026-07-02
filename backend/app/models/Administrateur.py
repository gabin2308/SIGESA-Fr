import re
from app.utils.validators import TELEPHONE_REGEX, NOM_REGEX

class Administrateur:
    def __init__(self, dico):
        self.id = dico.get('id')
        self.user_id = dico.get('user_id')

        # Validation NOM
        nom_brut = dico.get('nom')
        if nom_brut and re.match(NOM_REGEX, str(nom_brut).strip()):
            self.nom = str(nom_brut).strip()
        else:
            raise ValueError(f"Format du nom invalide ou absent : {nom_brut}")

        # Validation PRENOM
        prenom_brut = dico.get('prenom')
        if prenom_brut and re.match(NOM_REGEX, str(prenom_brut).strip()):
            self.prenom = str(prenom_brut).strip()
        else:
            raise ValueError(f"Format du prénom invalide ou absent : {prenom_brut}")

        # Validation TELEPHONE
        telephone_brut = dico.get('telephone')
        if telephone_brut is None or str(telephone_brut).strip() == "":
            self.telephone = None
        elif re.match(TELEPHONE_REGEX, str(telephone_brut).strip()):
            self.telephone = str(telephone_brut).strip()
        else:
            raise ValueError(f"Format du numéro de téléphone invalide : {telephone_brut}")

        self.date_creation = dico.get('date_creation')

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "nom": self.nom,
            "prenom": self.prenom,
            "telephone": self.telephone,
            "date_creation": self.date_creation,
        }

    def to_public_dict(self):
        return {
            "nom": self.nom,
            "prenom": self.prenom,
        }

    def nom_complet(self):
        return f"{self.prenom} {self.nom}".strip()