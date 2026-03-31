# models/bien.py

class Bien:
    def __init__(self, dico):
        self.id               = dico.get('id')
        self.titre            = dico.get('titre')
        self.description      = dico.get('description')
        self.type             = dico.get('type')
        self.type_location    = dico.get('type_location')  # 'longue_duree' | 'courte_duree'
        self.surface          = dico.get('surface')
        self.nb_pieces        = dico.get('nb_pieces')
        self.nb_chambres      = dico.get('nb_chambres')
        self.loyer            = dico.get('loyer')
        self.charges          = dico.get('charges', 0)
        self.depot_garantie   = dico.get('depot_garantie', 0)
        self.disponible       = dico.get('disponible', 1)
        self.date_disponibilite = dico.get('date_disponibilite')
        # self.id_proprietaire  = dico.get('id_proprietaire')
        self.photos           = dico.get('photos', [])
        self.adresse          = dico.get('adresse', None)

    def to_dict(self):
        return self.__dict__

    def __repr__(self):
        return f"<Bien {self.id} - {self.titre}>"