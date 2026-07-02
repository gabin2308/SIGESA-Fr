import re
from marshmallow import ValidationError

# Téléphone : au moins 6 chiffres réels présents, format global limité à 6-20 caractères
# Le lookahead (?=(?:.*\d){6,}) empêche les chaînes composées uniquement de symboles
# (ex: "------", "((()))") de passer comme numéros valides
TELEPHONE_REGEX = re.compile(r"^(?=(?:.*\d){6,})[0-9+()\-\s]{6,20}$")

# Nom : lettres accentuées, apostrophes, tirets, espaces — bornes 1 à 50 caractères
# Plages À-Ö / Ø-ö / ø-ÿ pour exclure proprement × (0xD7) et ÷ (0xF7)
NOM_REGEX = re.compile(r"^[A-Za-zÀ-ÖØ-öø-ÿ' -]{1,50}$")

# Email : pattern simple et non ambigu, sans quantificateurs imbriqués (pas de risque ReDoS)
EMAIL_REGEX = re.compile(
    r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$"
)

# Limites défensives contre les entrées anormalement longues (DoS applicatif basique)
MAX_TELEPHONE_LEN = 20
MAX_NOM_LEN = 50
MAX_EMAIL_LEN = 254  # limite RFC 5321


def is_valid_telephone(telephone: object) -> bool:
    if not isinstance(telephone, str):
        return False
    telephone = telephone.strip()
    if not telephone or len(telephone) > MAX_TELEPHONE_LEN:
        return False
    return TELEPHONE_REGEX.fullmatch(telephone) is not None


def is_valid_nom(nom: object) -> bool:
    if not isinstance(nom, str):
        return False
    nom = nom.strip()
    if not nom or len(nom) > MAX_NOM_LEN:
        return False
    return NOM_REGEX.fullmatch(nom) is not None


def is_valid_email(email: object) -> bool:
    if not isinstance(email, str):
        return False
    email = email.strip()
    if not email or len(email) > MAX_EMAIL_LEN:
        return False
    return EMAIL_REGEX.fullmatch(email) is not None


# ──────────────────────────────────────────────────────────────────
# VALIDATEUR MARSHMALLOW PARTAGÉ
# ──────────────────────────────────────────────────────────────────
def validate_password_strength(password: str) -> None:
    """Au moins 1 majuscule, 1 minuscule, 1 chiffre.
    La longueur (min/max) est contrôlée séparément via validate.Length
    dans le champ Marshmallow, cette fonction ne s'occupe que de la complexité.
    Utilisée par AuthController (UserRegisterSchema) et AgentController
    (AgentCreateSchema) — source unique pour éviter toute divergence des
    règles de complexité entre les deux points de création de compte."""
    if not any(c.isupper() for c in password):
        raise ValidationError("Le mot de passe doit contenir au moins une majuscule.")
    if not any(c.islower() for c in password):
        raise ValidationError("Le mot de passe doit contenir au moins une minuscule.")
    if not any(c.isdigit() for c in password):
        raise ValidationError("Le mot de passe doit contenir au moins un chiffre.")