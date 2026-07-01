
class OffreStage:
    def __init__(self, dico):
        self.id = dico.get('id')
        self.service_id = dico.get('service_id')
        self.titre = dico.get('titre')
        self.description = dico.get('description')
        self.profil_recherche = dico.get('profil_recherche')
        self.duree = dico.get('duree')
        self.date_debut = dico.get('date_debut')
        self.date_fin = dico.get('date_fin')
        self.nombre_places = dico.get('nombre_places', 1)
        self.date_limite_candidature = dico.get('date_limite_candidature')
        self.statut = dico.get('statut', 'brouillon')
        self.cree_par = dico.get('cree_par')
        self.date_creation = dico.get('date_creation')

    def to_dict(self):
        return {
            "id": self.id,
            "service_id": self.service_id,
            "titre": self.titre,
            "description": self.description,
            "profil_recherche": self.profil_recherche,
            "duree": self.duree,
            "date_debut": self.date_debut,
            "date_fin": self.date_fin,
            "nombre_places": self.nombre_places,
            "date_limite_candidature": self.date_limite_candidature,
            "statut": self.statut,
            "cree_par": self.cree_par,
            "date_creation": self.date_creation
        }
