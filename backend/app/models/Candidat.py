import re

# Expressions régulières globales pour la validation
EMAIL_REGEX = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
PHONE_REGEX = r"^\+?[0-9]{9,15}$"

class Candidat:
    def __init__(self, dico):
        self.id = dico.get('id')
        self.user_id = dico.get('user_id')
        self.nom = dico.get('nom')
        self.prenom = dico.get('prenom')
        
        # --- CORRECTION SÉCURITÉ HEROZION : EMAIL ---
        email_brut = dico.get('email')
        if email_brut:
            email_clean = str(email_brut).strip()
            if re.match(EMAIL_REGEX, email_clean):
                self.email = email_clean
            else:
                raise ValueError(f"Format de l'adresse email invalide : {email_brut}")
        else:
            self.email = None

        # --- CORRECTION SÉCURITÉ HEROZION : TELEPHONE ---
        tel_brut = dico.get('telephone')
        if tel_brut:
            tel_clean = str(tel_brut).strip()
            if re.match(PHONE_REGEX, tel_clean):
                self.telephone = tel_clean
            else:
                raise ValueError(f"Format du numéro de téléphone invalide : {tel_brut}")
        else:
            self.telephone = None

        self.cv_chemin = dico.get('cv_chemin')
        self.lettre_motivation_chemin = dico.get('lettre_motivation_chemin')
        self.date_creation = dico.get('date_creation')

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "nom": self.nom,
            "prenom": self.prenom,
            "email": self.email,
            "telephone": self.telephone,
            "cv_chemin": self.cv_chemin,
            "lettre_motivation_chemin": self.lettre_motivation_chemin,
            "date_creation": self.date_creation
        }