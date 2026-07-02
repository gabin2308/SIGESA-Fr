import sqlite3
import os

# Importations de tes composants
from app.models.Utilisateur import Utilisateur
from app.dao.UtilisateurDao import UtilisateurDaoSQLite
from app.services.UtilisateurService import UtilisateurService

def executer_flux_integration():
    # Correction : Assure-toi que le chemin est relatif à la racine du projet backend
    db_path = os.path.join("app", "database", "database.db")
    
    if not os.path.exists(db_path):
        print(f"❌ Erreur : Impossible de trouver la base SQLite sur {db_path}")
        return

    print("=" * 70)
    print("🧪 RUN : SCAN DE BOUT EN BOUT (MODÈLE -> SERVICE -> DAO RÉEL)")
    print("=" * 70)

    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row 
    
    try:
        dao = UtilisateurDaoSQLite(conn)
        service = UtilisateurService(dao)

        # ------------------------------------------------------------------
        # ETAPE 1 : Test du cycle nominal (Création réussie)
        # ------------------------------------------------------------------
        print("\n🔹 [SCÉNARIO 1] : Inscription d'un utilisateur valide...")
        
        # On ne passe que les données métier. Le hash sera généré par le service.
        dict_gabin = {
            "identifiant": "gabin_prod_test",
            "email": "gabin.ok@ambassade.cm",
            "role": "administrateur"
        }
        user_gabin = Utilisateur(dict_gabin)
        user_gabin.telephone = "+33 6.12.34.56.78" 
        
        # CORRECTION : Passage du mot de passe en clair
        user_cree = service.inscrire_utilisateur(user_gabin, "SecretPassword123!")
        print(f"   ✔️ Succès ! Utilisateur inséré en base avec l'ID : {user_cree.id}")
        
        user_verif = service.obtenir_par_id(user_cree.id)
        print(f"   ✔️ Vérification DAO : Lu '{user_verif.identifiant}' avec le rôle '{user_verif.role}'")

        # ------------------------------------------------------------------
        # ETAPE 2 : Test des barrières du Modèle (Email invalide)
        # ------------------------------------------------------------------
        print("\n🔹 [SCÉNARIO 2] : Blocage immédiat par le Modèle (Email corrompu)...")
        try:
            dict_hacker = {"identifiant": "hacker_db", "email": "hacker@domain.c", "role": "user"}
            Utilisateur(dict_hacker)
            print("   ❌ Échec : Le modèle a laissé passer un email invalide !")
        except ValueError as e:
            print(f"   🔒 [BARRIÈRE MODÈLE OK] Intercepté à l'initiation : {e}")

        # ------------------------------------------------------------------
        # ETAPE 3 : Test des barrières du Service (Téléphone / Métier)
        # ------------------------------------------------------------------
        print("\n🔹 [SCÉNARIO 3] : Blocage par le Service (Contrainte Téléphone)...")
        try:
            user_bad_tel = Utilisateur({"identifiant": "user_bad_tel", "email": "user.tel@ambassade.cm", "role": "etudiant"})
            user_bad_tel.telephone = "06-PAS-DE-LETTRES"
            
            # CORRECTION : Passage du mot de passe en clair
            service.inscrire_utilisateur(user_bad_tel, "Password123!")
            print("   ❌ Échec : Le service a accepté un format de téléphone corrompu !")
        except ValueError as e:
            print(f"   🔒 [BARRIÈRE SERVICE OK] Intercepté à la validation : {e}")

        # ------------------------------------------------------------------
        # ETAPE 4 : Test de Détection de Doublons (Requête DAO)
        # ------------------------------------------------------------------
        print("\n🔹 [SCÉNARIO 4] : Blocage de doublon sur l'adresse Email...")
        try:
            user_doublon = Utilisateur({"identifiant": "autre_nom", "email": "gabin.ok@ambassade.cm", "role": "stagiaire"})
            
            # CORRECTION : Passage du mot de passe en clair
            service.inscrire_utilisateur(user_doublon, "Password123!")
            print("   ❌ Échec : Le doublon d'email n'a pas été bloqué !")
        except ValueError as e:
            print(f"   🔒 [BARRIÈRE MÉTIER OK] Doublon détecté via le DAO : {e}")

    except Exception as e:
        print(f"💥 Erreur critique durant le test : {e}")
        
    finally:
        print("\n🧹 [NETTOYAGE] Annulation des écritures de test (Rollback)...")
        conn.rollback()
        conn.close()
        print("✔️ Base de données nettoyée et sécurisée.")
        print("=" * 70)

if __name__ == "__main__":
    executer_flux_integration()