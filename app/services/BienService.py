
from app.dao.BienDAO import BienSqliteDAO
from app.models.Bien import Bien

class BienService:

    def __init__(self):
        self.dao = BienSqliteDAO()

    def getAllBiens(self):
        return self.dao.getAll()

    def getBienById(self, bien_id):
        bien = self.dao.getById(bien_id)
        if bien is None:
            raise ValueError(f"Bien {bien_id} introuvable")
        return bien

    def searchBiens(self, filters=None):
            return self.dao.search(filters)
    def addBien(self, form_data, photos=[], adresse=None):
        bien = Bien({
            "titre":             form_data.get('titre'),
            "description":       form_data.get('description'),
            "type":              form_data.get('type'),
            "type_location":     form_data.get('type_location'),
            "surface":           float(form_data['surface'])           if form_data.get('surface')        else None,
            "nb_pieces":         int(form_data['nb_pieces'])           if form_data.get('nb_pieces')      else None,
            "nb_chambres":       int(form_data['nb_chambres'])         if form_data.get('nb_chambres')    else None,
            "loyer":             float(form_data['loyer'])             if form_data.get('loyer')          else None,
            "charges":           float(form_data['charges'])           if form_data.get('charges')        else 0,
            "depot_garantie":    float(form_data['depot_garantie'])    if form_data.get('depot_garantie') else 0,
            "disponible":        1,
            "date_disponibilite": form_data.get('date_disponibilite'),
            "id_proprietaire":   form_data.get('id_proprietaire')
        })
        self._validate(bien)
        return self.dao.addBien(bien, photos=photos, adresse=adresse)

        self._validate(bien)
        return self.dao.addBien(bien, photos=photos, adresse=adresse)

    def updateBien(self, bien_id, form_data, photos=None, adresse=None):
        bien = self.dao.getById(bien_id)
        if bien is None:
            raise ValueError(f"Bien {bien_id} introuvable")

        bien.titre            = form_data.get('titre', bien.titre)
        bien.description      = form_data.get('description', bien.description)
        bien.type             = form_data.get('type', bien.type)
        bien.type_location    = form_data.get('type_location', bien.type_location)
        bien.surface          = form_data.get('surface', bien.surface)
        bien.nb_pieces        = form_data.get('nb_pieces', bien.nb_pieces)
        bien.nb_chambres      = form_data.get('nb_chambres', bien.nb_chambres)
        bien.loyer            = form_data.get('loyer', bien.loyer)
        bien.charges          = form_data.get('charges', bien.charges)
        bien.depot_garantie   = form_data.get('depot_garantie', bien.depot_garantie)
        bien.disponible       = form_data.get('disponible', bien.disponible)
        bien.date_disponibilite = form_data.get('date_disponibilite', bien.date_disponibilite)

        self._validate(bien)
        self.dao.update(bien, photos=photos, adresse=adresse)

    def deleteBien(self, bien_id):
        bien = self.dao.getById(bien_id)
        if bien is None:
            raise ValueError(f"Bien {bien_id} introuvable")
        self.dao.delete(bien_id)

    def _validate(self, bien):
        if not bien.titre:
            raise ValueError("Le titre est obligatoire")
        if not bien.loyer or bien.loyer <= 0:
            raise ValueError("Le loyer doit être supérieur à 0")
        if bien.type_location not in ('longue_duree', 'courte_duree'):
            raise ValueError("Type de location invalide")
        

    