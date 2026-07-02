import re

# Expression régulière stricte pour valider l'email
EMAIL_REGEX = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"

class Utilisateur:
    def __init__(self, dico):
        self.id = dico.get('id')
        self.identifiant = dico.get('identifiant')
        
        # --- CORRECTION SÉCURITÉ HEROZION FOR EMAIL ---
        email_brut = dico.get('email')
        if email_brut and re.match(EMAIL_REGEX, str(email_brut).strip()):
            self.email = str(email_brut).strip()
        else:
            # Si l'email est manquant ou mal configuré, on lève une erreur
            raise ValueError(f"Format de l'adresse email invalide ou absente : {email_brut}")
        # -----------------------------------------------

        self.mot_de_passe_hash = dico.get('mot_de_passe_hash')
        self.role = dico.get('role')
        self.actif = dico.get('actif', 1)
        self.date_creation = dico.get('date_creation')
        self.derniere_connexion = dico.get('derniere_connexion')

    def to_dict(self):
        return {
            "id": self.id,
            "identifiant": self.identifiant,
            "email": self.email,
            "role": self.role,
            "actif": bool(self.actif)
        }
    
    def to_public_dict(self):
        return {
            "id": self.id,
            "email": self.email,
            "role": self.role
            # Ne pas inclure le mot de passe hashé, ni les clés internes de la DB
        }