class Entretien:
    def __init__(self, dico):
        self.id = dico.get('id')
        self.candidature_id = dico.get('candidature_id')
        self.date_entretien = dico.get('date_entretien')
        self.notes = dico.get('notes')
        self.appreciation = dico.get('appreciation')

    def to_dict(self):
        return {
            "id": self.id,
            "candidature_id": self.candidature_id,
            "date_entretien": self.date_entretien,
            "notes": self.notes,
            "appreciation": self.appreciation
        }