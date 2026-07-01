
class HistoriqueCandidature:
    def __init__(self, dico):
        self.id = dico.get('id')
        self.candidature_id = dico.get('candidature_id')
        self.statut = dico.get('statut')
        self.date_changement = dico.get('date_changement')
        self.commentaire = dico.get('commentaire')
        self.modifie_par = dico.get('modifie_par')

    def to_dict(self):
        return {
            "id": self.id,
            "candidature_id": self.candidature_id,
            "statut": self.statut,
            "date_changement": self.date_changement,
            "commentaire": self.commentaire,
            "modifie_par": self.modifie_par
        }