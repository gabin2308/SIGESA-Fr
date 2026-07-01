class EvaluationStage:
    def __init__(self, dico):
        self.id = dico.get('id')
        self.stagiaire_id = dico.get('stagiaire_id')
        self.date_evaluation = dico.get('date_evaluation')
        self.contenu = dico.get('contenu')
        self.note_globale = dico.get('note_globale')
        self.evalue_par = dico.get('evalue_par')

    def to_dict(self):
        return {
            "id": self.id,
            "stagiaire_id": self.stagiaire_id,
            "date_evaluation": self.date_evaluation,
            "contenu": self.contenu,
            "note_globale": self.note_globale,
            "evalue_par": self.evalue_par
        }

