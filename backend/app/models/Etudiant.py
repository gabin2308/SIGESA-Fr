import re

# Expression régulière pour valider le téléphone (9 à 15 chiffres, accepte un + optionnel)
PHONE_REGEX = r"^\+?[0-9]{9,15}$"

class Etudiant:
    def __init__(self, dico):
        self.id = dico.get('id')
        self.user_id = dico.get('user_id')
        self.nom = dico.get('nom')
        self.prenom = dico.get('prenom')
        self.date_naissance = dico.get('date_naissance')
        self.lieu_naissance = dico.get('lieu_naissance')
        
        # --- CORRECTION SÉCURITÉ HEROZION FOR TELEPHONE ---
        tel_brut = dico.get('telephone')
        if tel_brut and re.match(PHONE_REGEX, str(tel_brut).strip()):
            self.telephone = str(tel_brut).strip()
        else:
            # Tu peux lever une erreur ou assigner None/vide selon la flexibilité voulue
            raise ValueError(f"Format du numéro de téléphone invalide ou absent : {tel_brut}")
        # --------------------------------------------------
        
        self.adresse = dico.get('adresse')
        self.ville = dico.get('ville')
        self.code_postal = dico.get('code_postal')
        self.universite = dico.get('universite')
        self.filiere = dico.get('filiere')
        self.niveau_etude = dico.get('niveau_etude')
        self.statut = dico.get('statut', 'actif')
        self.date_creation = dico.get('date_creation')
        self.date_maj = dico.get('date_maj')

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "nom": self.nom,
            "prenom": self.prenom,
            "date_naissance": self.date_naissance,
            "lieu_naissance": self.lieu_naissance,
            "telephone": self.telephone,
            "adresse": self.adresse,
            "ville": self.ville,
            "code_postal": self.code_postal,
            "universite": self.universite,
            "filiere": self.filiere,
            "niveau_etude": self.niveau_etude,
            "statut": self.statut,
            "date_creation": self.date_creation,
            "date_maj": self.date_maj
        }