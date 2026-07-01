import unittest
from unittest.mock import MagicMock
import re

from app.services.UtilisateurService import UtilisateurService
from app.models.Utilisateur import Utilisateur
from app.dao.UtilisateurDAOInterface import UtilisateurDAOInterface


class TestUtilisateurService(unittest.TestCase):

    def setUp(self):
        """Configuration initiale exécutée avant chaque test."""
        self.mock_dao = MagicMock(spec=UtilisateurDAOInterface)
        self.service = UtilisateurService(self.mock_dao)

    # ------------------------------------------------------------------
    # TESTS DE VALIDATION : IDENTIFIANT
    # ------------------------------------------------------------------
    def test_validation_identifiant_vide_leves_erreur(self):
        # On crée d'abord un utilisateur valide pour contourner le __init__ du modèle
        user = Utilisateur({"identifiant": "gabin", "email": "test@test.com", "role": "admin"})
        # Puis on modifie l'identifiant pour tester le service
        user.identifiant = "   "
        with self.assertRaises(ValueError) as context:
            self.service._valider_donnees_utilisateur(user)
        self.assertEqual(str(context.exception), "L'identifiant ne peut pas être vide.")

    def test_validation_identifiant_trop_long_leves_erreur(self):
        user = Utilisateur({"identifiant": "gabin", "email": "test@test.com", "role": "admin"})
        user.identifiant = "a" * 51
        with self.assertRaises(ValueError) as context:
            self.service._valider_donnees_utilisateur(user)
        self.assertEqual(str(context.exception), "L'identifiant est trop long (maximum 50 caractères).")

    # ------------------------------------------------------------------
    # TESTS DE VALIDATION : EMAIL
    # ------------------------------------------------------------------
    def test_validation_email_invalide_leves_erreur(self):
        emails_invalides = ["test", "test@domain", "test@domain.", "@domain.com", "user@domain.c"]
        for email in emails_invalides:
            with self.subTest(email=email):
                # Soit le modèle intercepte à l'initialisation, soit le service bloque après.
                # Dans les deux cas, injecter un email invalide DOIT lever une ValueError.
                with self.assertRaises(ValueError):
                    user = Utilisateur({"identifiant": "gabin", "email": email, "role": "admin"})
                    self.service._valider_donnees_utilisateur(user)

    def test_validation_email_trop_long_leves_erreur(self):
        user = Utilisateur({"identifiant": "gabin", "email": "test@test.com", "role": "admin"})
        user.email = ("a" * 95) + "@test.com"
        with self.assertRaises(ValueError) as context:
            self.service._valider_donnees_utilisateur(user)
        self.assertEqual(str(context.exception), "L'adresse email est trop longue (maximum 100 caractères).")

    # ------------------------------------------------------------------
    # TESTS DE VALIDATION : TÉLÉPHONE
    # ------------------------------------------------------------------
    def test_validation_telephone_valide_reussit(self):
        user = Utilisateur({"identifiant": "gabin", "email": "test@test.com", "role": "admin"})
        formats_valides = ["+33 6 12 34 56 78", "06-12-34-56-78", "06.12.34.56.78", "+237699999999"]
        
        for tel in formats_valides:
            with self.subTest(tel=tel):
                user.telephone = tel
                self.service._valider_donnees_utilisateur(user)

    def test_validation_telephone_invalide_leves_erreur(self):
        user = Utilisateur({"identifiant": "gabin", "email": "test@test.com", "role": "admin"})
        user.telephone = "12345"
        
        with self.assertRaises(ValueError) as context:
            self.service._valider_donnees_utilisateur(user)
        self.assertIn("Le format du numéro de téléphone est invalide", str(context.exception))

    # ------------------------------------------------------------------
    # TESTS MÉTIER : INSCRIPTION / CRÉATION
    # ------------------------------------------------------------------
    def test_inscrire_utilisateur_doublon_email_leves_erreur(self):
        user = Utilisateur({"identifiant": "gabin", "email": "deja@pris.com", "role": "admin"})
        
        self.mock_dao.exists_by_identifiant.return_value = False
        self.mock_dao.exists_by_email.return_value = True

        with self.assertRaises(ValueError) as context:
            self.service.inscrire_utilisateur(user)
        self.assertEqual(str(context.exception), "L'adresse email 'deja@pris.com' est déjà enregistrée.")
        self.mock_dao.create.assert_not_called()

    def test_inscrire_utilisateur_succes(self):
        user = Utilisateur({"identifiant": "gabin", "email": "nouveau@test.com", "role": "admin"})
        
        self.mock_dao.exists_by_identifiant.return_value = False
        self.mock_dao.exists_by_email.return_value = False
        self.mock_dao.create.return_value = user

        resultat = self.service.inscrire_utilisateur(user)
        
        self.assertEqual(resultat, user)
        self.mock_dao.create.assert_called_once_with(user)


if __name__ == "__main__":
    unittest.main()
