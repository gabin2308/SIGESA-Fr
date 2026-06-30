# 🇨🇲 SIGESACAM-FR

**Système Intégré de Gestion des Étudiants et des Stagiaires de l'Ambassade du Cameroun en France**

SIGESACAM-FR est une application web sécurisée conçue pour centraliser la gestion administrative des étudiants camerounais résidant en France ainsi que le recrutement, le suivi et l'encadrement des stagiaires accueillis au sein de l'Ambassade du Cameroun en France.

Développée dans une démarche de modernisation des services diplomatiques, cette plateforme vise à dématérialiser les procédures, améliorer le suivi des dossiers et faciliter la prise de décision grâce à des tableaux de bord et des statistiques.

## 🚀 Fonctionnalités principales

### 👨‍🎓 Gestion des étudiants

* Création et gestion des comptes étudiants.
* Enregistrement des informations administratives et académiques.
* Dépôt et gestion des documents (passeport, carte consulaire, certificat de scolarité, carte de séjour, etc.).
* Mise à jour du profil étudiant.
* Consultation de l'état du dossier administratif.

### 📄 Gestion des stages

* Publication des offres de stage par les différents services de l'Ambassade.
* Dépôt des candidatures en ligne.
* Téléversement du CV, de la lettre de motivation et des pièces justificatives.
* Suivi en temps réel de l'évolution des candidatures.

### 🏛️ Administration

* Gestion des utilisateurs et des rôles.
* Gestion des étudiants, des candidatures et des stagiaires.
* Validation ou rejet des dossiers.
* Affectation des stagiaires aux différents services.
* Désignation des encadrants.
* Gestion des documents administratifs.

### 📊 Tableau de bord

* Nombre d'étudiants inscrits.
* Nombre de candidatures.
* Nombre de stagiaires actifs.
* Répartition par université, ville, niveau d'étude et service.
* Statistiques et graphiques pour faciliter la prise de décision.

### 📂 Gestion documentaire

* Archivage sécurisé des documents.
* Consultation et téléchargement des pièces justificatives.
* Historique des dépôts.

### 🔔 Notifications

* Validation ou rejet des candidatures.
* Demande de pièces complémentaires.
* Notifications relatives aux stages.
* Alertes sur les documents expirés.

## 🔐 Sécurité

L'application repose sur une architecture sécurisée intégrant :

* une authentification par jetons (JWT) ;
* une gestion des rôles et des permissions (RBAC) ;
* le chiffrement des mots de passe avec BCrypt ;
* la protection des données personnelles ;
* la traçabilité des actions administratives (journal d'audit).

## 🛠️ Technologies

### Backend

* Python
* Flask
* SQLAlchemy
* Flask-JWT-Extended
* Marshmallow
* Flask-Migrate

### Frontend

* React
* Vite
* Tailwind CSS
* Axios
* React Router

### Base de données

* SQLite (développement)
* PostgreSQL (production)

## 🎯 Objectif

SIGESACAM-FR a pour objectif de moderniser la gestion des étudiants camerounais et des stagiaires de l'Ambassade du Cameroun en France en proposant une plateforme centralisée, sécurisée et intuitive permettant d'améliorer la qualité des services administratifs, de simplifier les procédures et de faciliter le suivi des dossiers.

Ce projet met en œuvre une architecture moderne basée sur une API REST sécurisée, une gestion avancée des rôles (RBAC), une administration centralisée des données et des outils d'aide à la décision destinés aux responsables des différents services de l'Ambassade.
