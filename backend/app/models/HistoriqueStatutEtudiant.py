class HistoriqueStatutEtudiant:
    def __init__(self, dico):
        self.id = dico.get('id')
        self.etudiant_id = dico.get('etudiant_id')
        self.ancien_statut = dico.get('ancien_statut')
        self.nouveau_statut = dico.get('nouveau_statut')
        self.date_changement = dico.get('date_changement')
        self.commentaire = dico.get('commentaire')
        self.modifie_par = dico.get('modifie_par')

    def to_dict(self):
        return {
            "id": self.id,
            "etudiant_id": self.etudiant_id,
            "ancien_statut": self.ancien_statut,
            "nouveau_statut": self.nouveau_statut,
            "date_changement": self.date_changement,
            "commentaire": self.commentaire,
            "modifie_par": self.modifie_par
        }