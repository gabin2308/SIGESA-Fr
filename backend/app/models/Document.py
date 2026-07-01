class Document:
    TYPES_VALIDES = (
        'carte_consulaire', 'certificat_scolarite', 'passeport',
        'titre_sejour', 'attestation', 'autre'
    )
    STATUTS_VALIDES = ('en_attente', 'valide', 'rejete', 'expire')

    def __init__(self, dico):
        self.id = dico.get('id')
        self.etudiant_id = dico.get('etudiant_id')
        self.stagiaire_id = dico.get('stagiaire_id')
        self.type_document = dico.get('type_document')
        self.nom_fichier = dico.get('nom_fichier')
        self.chemin_fichier = dico.get('chemin_fichier')
        self.date_upload = dico.get('date_upload')
        self.date_expiration = dico.get('date_expiration')
        self.statut = dico.get('statut', 'en_attente')
        self.commentaire_validation = dico.get('commentaire_validation')
        self.valide_par = dico.get('valide_par')
        self.date_validation = dico.get('date_validation')

        # Contrainte XOR : lié à un étudiant OU un stagiaire, jamais les deux
        if (self.etudiant_id is not None) == (self.stagiaire_id is not None):
            raise ValueError(
                "Un document doit être lié soit à un étudiant, soit à un stagiaire (jamais les deux, jamais aucun)."
            )

    def to_dict(self):
        return {
            "id": self.id,
            "etudiant_id": self.etudiant_id,
            "stagiaire_id": self.stagiaire_id,
            "type_document": self.type_document,
            "nom_fichier": self.nom_fichier,
            "chemin_fichier": self.chemin_fichier,
            "date_upload": self.date_upload,
            "date_expiration": self.date_expiration,
            "statut": self.statut,
            "commentaire_validation": self.commentaire_validation,
            "valide_par": self.valide_par,
            "date_validation": self.date_validation
        }