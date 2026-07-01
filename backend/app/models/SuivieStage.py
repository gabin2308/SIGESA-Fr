class SuiviStage:
    def __init__(self, dico):
        self.id = dico.get('id')
        self.stagiaire_id = dico.get('stagiaire_id')
        self.date_note = dico.get('date_note')
        self.note = dico.get('note')
        self.auteur_id = dico.get('auteur_id')

    def to_dict(self):
        return {
            "id": self.id,
            "stagiaire_id": self.stagiaire_id,
            "date_note": self.date_note,
            "note": self.note,
            "auteur_id": self.auteur_id
        }