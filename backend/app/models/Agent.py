import re

# --- Regex de validation ---
TELEPHONE_REGEX = r"^[0-9+()\-\s]{6,20}$"
NOM_REGEX = r"^[A-Za-zÀ-ÖØ-öø-ÿ\-'\s]{1,50}$"


class Agent:
    def __init__(self, dico):
        self.id = dico.get('id')
        self.user_id = dico.get('user_id')

        # --- CORRECTION SÉCURITÉ HEROZION FOR NOM ---
        nom_brut = dico.get('nom')
        if nom_brut and re.match(NOM_REGEX, str(nom_brut).strip()):
            self.nom = str(nom_brut).strip()
        else:
            raise ValueError(f"Format du nom invalide ou absent : {nom_brut}")
        # -----------------------------------------------

        # --- CORRECTION SÉCURITÉ HEROZION FOR PRENOM ---
        prenom_brut = dico.get('prenom')
        if prenom_brut and re.match(NOM_REGEX, str(prenom_brut).strip()):
            self.prenom = str(prenom_brut).strip()
        else:
            raise ValueError(f"Format du prénom invalide ou absent : {prenom_brut}")
        # -----------------------------------------------

        # --- CORRECTION SÉCURITÉ HEROZION FOR TELEPHONE ---
        telephone_brut = dico.get('telephone')
        if telephone_brut is None or str(telephone_brut).strip() == "":
            self.telephone = None
        elif re.match(TELEPHONE_REGEX, str(telephone_brut).strip()):
            self.telephone = str(telephone_brut).strip()
        else:
            raise ValueError(f"Format du numéro de téléphone invalide : {telephone_brut}")
        # -----------------------------------------------

        # --- CORRECTION SÉCURITÉ HEROZION FOR SERVICE_ID ---
        service_id_brut = dico.get('service_id')
        if service_id_brut is None or service_id_brut == "":
            self.service_id = None
        else:
            try:
                self.service_id = int(service_id_brut)
            except (ValueError, TypeError):
                raise ValueError(f"service_id invalide, entier attendu : {service_id_brut}")
        # -----------------------------------------------

        self.date_creation = dico.get('date_creation')

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "nom": self.nom,
            "prenom": self.prenom,
            "telephone": self.telephone,
            "service_id": self.service_id,
            "date_creation": self.date_creation,
        }

    def to_public_dict(self):
        return {
            "id": self.id,
            "nom": self.nom,
            "prenom": self.prenom,
            "service_id": self.service_id,
            # Ne pas exposer user_id ni date_creation aux rôles non autorisés
        }

    def nom_complet(self):
        return f"{self.prenom} {self.nom}".strip()