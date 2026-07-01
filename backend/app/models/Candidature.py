class Candidature:
    def __init__(self, dico):
        self.id = dico.get('id')
        self.candidat_id = dico.get('candidat_id')
        self.offre_id = dico.get('offre_id')
        self.statut = dico.get('statut', 'deposee')
        self.date_depot = dico.get('date_depot')
        self.date_maj = dico.get('date_maj')

    def to_dict(self):
        return {
            "id": self.id,
            "candidat_id": self.candidat_id,
            "offre_id": self.offre_id,
            "statut": self.statut,
            "date_depot": self.date_depot,
            "date_maj": self.date_maj
        }