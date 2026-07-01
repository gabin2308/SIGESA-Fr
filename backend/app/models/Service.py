class Service:
    def __init__(self, dico):
        self.id = dico.get('id')
        self.nom = dico.get('nom')
        self.description = dico.get('description')

    def to_dict(self):
        return {
            "id": self.id,
            "nom": self.nom,
            "description": self.description
        }
