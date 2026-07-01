# User Stories — SIGESACAM-FR (V1)

Format : *En tant que [rôle], je veux [action], afin de [bénéfice].*
Chaque story est accompagnée de critères d'acceptation permettant de vérifier qu'elle est correctement implémentée.

---

## Module 1 — Gestion des utilisateurs et des rôles

**US-1.1** En tant qu'administrateur, je veux créer un compte utilisateur en lui attribuant un rôle, afin de donner accès à l'application aux agents et encadrants concernés.
- Critères d'acceptation : le formulaire impose un email unique, un mot de passe initial, et un rôle parmi la liste définie ; un email de bienvenue est optionnel en V1.

**US-1.2** En tant qu'administrateur, je veux désactiver un compte utilisateur, afin de retirer l'accès à une personne qui quitte le service.
- Critères d'acceptation : un compte désactivé ne peut plus se connecter, mais son historique d'actions reste conservé.

**US-1.3** En tant qu'utilisateur (tout rôle), je veux me connecter avec mon identifiant et mon mot de passe, afin d'accéder à mon espace.
- Critères d'acceptation : 3 tentatives échouées affichent un message d'erreur générique (sans préciser si c'est l'email ou le mot de passe qui est faux).

**US-1.4** En tant qu'utilisateur, je veux réinitialiser mon mot de passe oublié, afin de retrouver l'accès à mon compte sans intervention de l'administrateur.
- Critères d'acceptation : un lien de réinitialisation est envoyé par email et expire après un délai défini.

**US-1.5** En tant que système, je veux restreindre chaque action de l'API au rôle autorisé, afin qu'un utilisateur ne puisse pas accéder à des données ou actions hors de son périmètre.
- Critères d'acceptation : toute requête vers une route non autorisée pour le rôle renvoie une erreur d'accès refusé (403), testée pour chaque rôle.

---

## Module 2 — Gestion des étudiants

**US-2.1** En tant qu'agent, je veux créer la fiche d'un étudiant, afin de l'enregistrer dans le système de suivi.
- Critères d'acceptation : les champs obligatoires (nom, prénom, email, université, filière) sont validés avant enregistrement.

**US-2.2** En tant qu'étudiant, je veux mettre à jour mes coordonnées (adresse, téléphone), afin que l'ambassade dispose d'informations à jour.
- Critères d'acceptation : l'étudiant ne peut modifier que les champs autorisés (pas son statut administratif, par exemple).

**US-2.3** En tant qu'agent, je veux rechercher un étudiant par nom, université ou statut, afin de retrouver rapidement un dossier.
- Critères d'acceptation : la recherche retourne des résultats en moins de 2 secondes pour une base de quelques centaines d'étudiants.

**US-2.4** En tant qu'agent, je veux modifier le statut d'un étudiant (actif, en fin de cursus, retour au pays), afin de refléter sa situation réelle.
- Critères d'acceptation : chaque changement de statut est horodaté et conservé dans un historique consultable.

---

## Module 3 — Gestion des documents administratifs

**US-3.1** En tant qu'étudiant, je veux téléverser un document administratif (carte consulaire, passeport, titre de séjour...), afin de constituer mon dossier auprès de l'ambassade.
- Critères d'acceptation : seuls les formats PDF/image sont acceptés, avec une taille maximale définie ; une date d'expiration peut être saisie si applicable.

**US-3.2** En tant qu'agent, je veux valider ou rejeter un document déposé, afin de garantir la conformité du dossier de l'étudiant.
- Critères d'acceptation : un document rejeté affiche un motif visible par l'étudiant ; le statut passe à « en attente », « validé » ou « rejeté ».

**US-3.3** En tant que système, je veux détecter automatiquement les documents dont la date d'expiration approche, afin de déclencher une alerte.
- Critères d'acceptation : un document est marqué « à renouveler » dès qu'il entre dans la fenêtre d'alerte (seuil à confirmer, ex. 30 jours avant expiration) ; il est marqué « expiré » après la date.

**US-3.4** En tant qu'étudiant, je veux recevoir un email automatique lorsqu'un de mes documents approche de son expiration, afin de pouvoir le renouveler à temps.
- Critères d'acceptation : un seul email est envoyé par déclenchement d'alerte (pas de doublons), et un lien renvoie vers la fiche du document concerné.

**US-3.5** En tant qu'agent, je veux voir sur le tableau de bord la liste des documents arrivant à expiration, afin de relancer les étudiants concernés.
- Critères d'acceptation : la liste est triée par date d'expiration croissante et filtrable par type de document.

---

## Module 4 — Publication des offres de stage

**US-4.1** En tant qu'agent d'un service de l'ambassade, je veux créer une offre de stage, afin de la rendre visible aux candidats potentiels.
- Critères d'acceptation : les champs intitulé, service, description, durée, dates et date limite de candidature sont obligatoires ; l'offre est créée au statut « brouillon ».

**US-4.2** En tant qu'agent, je veux publier une offre en brouillon, afin de la rendre visible publiquement.
- Critères d'acceptation : une offre publiée n'est plus modifiable sur ses champs structurants (dates, intitulé) sans repasser en brouillon.

**US-4.3** En tant qu'agent, je veux clôturer une offre, afin d'empêcher de nouvelles candidatures une fois le poste pourvu ou le délai dépassé.
- Critères d'acceptation : une offre clôturée n'apparaît plus dans la liste des offres ouvertes aux candidats, mais reste consultable par l'agent.

**US-4.4** En tant que candidat, je veux consulter la liste des offres de stage publiées, afin d'identifier celles qui m'intéressent.
- Critères d'acceptation : seules les offres au statut « publiée » et non expirées sont visibles ; un filtre par service est disponible.

---

## Module 5 — Dépôt et suivi des candidatures

**US-5.1** En tant que candidat, je veux déposer une candidature sur une offre de stage, afin de postuler.
- Critères d'acceptation : le candidat doit joindre un CV (et éventuellement une lettre de motivation) ; une candidature est créée au statut « déposée ».

**US-5.2** En tant qu'agent, je veux consulter la liste des candidatures reçues pour une offre, afin de les traiter.
- Critères d'acceptation : la liste est triable par date de dépôt et filtrable par statut.

**US-5.3** En tant qu'agent, je veux présélectionner ou écarter une candidature, afin de filtrer les profils avant l'entretien.
- Critères d'acceptation : le passage au statut « présélectionnée » ou « non retenue » est enregistré avec la date et l'agent responsable.

**US-5.4** En tant qu'agent, je veux planifier un entretien pour une candidature présélectionnée, afin d'organiser l'évaluation du candidat.
- Critères d'acceptation : une date d'entretien peut être saisie ; le statut passe à « en entretien ».

**US-5.5** En tant qu'agent, je veux enregistrer une décision finale (acceptée / refusée) sur une candidature, afin de clôturer le processus de sélection.
- Critères d'acceptation : le candidat est notifié du résultat (email) ; une candidature acceptée déclenche la création automatique d'un dossier stagiaire (cf. US-6.1).

**US-5.6** En tant que candidat, je veux suivre l'état d'avancement de ma candidature, afin de savoir où j'en suis dans le processus.
- Critères d'acceptation : l'historique des statuts est visible dans l'espace candidat, avec les dates de chaque changement.

---

## Module 6 — Gestion des stagiaires et de leur encadrement

**US-6.1** En tant que système, je veux convertir automatiquement une candidature acceptée en dossier stagiaire, afin d'éviter une double saisie.
- Critères d'acceptation : le dossier stagiaire reprend les informations du candidat et de l'offre concernée.

**US-6.2** En tant qu'agent, je veux affecter un encadrant à un stagiaire, afin de définir qui assure le suivi durant le stage.
- Critères d'acceptation : l'encadrant sélectionné doit appartenir au service concerné par l'offre.

**US-6.3** En tant qu'encadrant, je veux consulter la liste des stagiaires qui me sont affectés, afin de suivre leur stage.
- Critères d'acceptation : seuls les stagiaires affectés à l'encadrant connecté sont visibles dans son espace.

**US-6.4** En tant qu'encadrant, je veux saisir une évaluation finale pour un stagiaire, afin de clôturer le suivi du stage.
- Critères d'acceptation : l'évaluation est horodatée et consultable par l'agent responsable du service.

---

## Module 7 — Tableau de bord

**US-7.1** En tant qu'agent, je veux voir sur le tableau de bord le nombre total d'étudiants par statut, afin d'avoir une vue d'ensemble rapide.
- Critères d'acceptation : les chiffres affichés correspondent en temps réel aux données enregistrées.

**US-7.2** En tant qu'agent, je veux voir le nombre de documents en attente de validation et ceux proches de l'expiration, afin de prioriser mes actions du jour.
- Critères d'acceptation : un clic sur l'indicateur renvoie vers la liste détaillée correspondante.

**US-7.3** En tant qu'agent, je veux voir la répartition des candidatures par statut pour les offres en cours, afin de suivre l'avancement du recrutement.
- Critères d'acceptation : les indicateurs sont filtrables par offre ou par service.

**US-7.4** En tant qu'administrateur, je veux voir le nombre de stagiaires actuellement en stage par service, afin d'avoir une visibilité globale sur l'activité.
- Critères d'acceptation : la donnée est cohérente avec la liste des dossiers stagiaires actifs.

---

## Synthèse de couverture

| Module du cahier des charges | Nombre de user stories |
|---|---|
| Utilisateurs et rôles | 5 |
| Gestion des étudiants | 4 |
| Documents administratifs | 5 |
| Offres de stage | 4 |
| Candidatures | 6 |
| Stagiaires et encadrement | 4 |
| Tableau de bord | 4 |
| **Total** | **32** |

*Points à valider avec l'encadrant, identiques à ceux du cahier des charges : seuil de déclenchement des alertes documentaires, niveau de détail de l'évaluation de stage, et champs précis du formulaire de candidature.*