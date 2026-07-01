class Stagiaire:
    def __init__(self, dico):
        self.id = dico.get('id')
        self.candidature_id = dico.get('candidature_id')
        self.service_id = dico.get('service_id')
        self.encadrant_id = dico.get('encadrant_id')
        self.date_debut = dico.get('date_debut')
        self.date_fin = dico.get('date_fin')
        self.statut = dico.get('statut', 'en_cours')
        self.date_creation = dico.get('date_creation')

    def to_dict(self):
        return {
            "id": self.id,
            "candidature_id": self.candidature_id,
            "service_id": self.service_id,
            "encadrant_id": self.encadrant_id,
            "date_debut": self.date_debut,
            "date_fin": self.date_fin,
            "statut": self.statut,
            "date_creation": self.date_creation
        }

