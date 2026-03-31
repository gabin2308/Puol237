import sqlite3
from app.models.Bien import Bien
from flask import current_app

class BienSqliteDAO:

    def __init__(self):

        self.databasename = current_app.root_path + "/database/database.db"

        #Connection à la base de données 

    def _getDbConnection(self):
        conn = sqlite3.connect(self.databasename)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        return conn   
    
        #Insertion des photos d'un bien dans la base de données

    def _insertPhotos(self, cursor, bien_id, photos):

        for principale , url in enumerate(photos):
            cursor.execute("INSERT INTO bien_photo(bien_id,url, principale) VALUES(?,?,?)",(bien_id, url, principale))

        #Récupération des photos d'un bien à partir de la base de données

    def _getPhotos(self, cursor, bien_id):
        rows = cursor.execute("SELECT url FROM bien_photo WHERE bien_id=? ORDER BY principale ASC", (bien_id,)).fetchall()
        return [row["url"] for row in rows]
    
        #Récupération de l'adresse d'un bien à partir de la base de données

    def _getAdresse(self, cursor, bien_id):
        row = cursor.execute(
            "SELECT * FROM adresse WHERE bien_id = ?", (bien_id,)
        ).fetchone()
        return dict(row) if row else None
    
        # Ajout d'une photo à un bien dans la base de données, avec gestion de l'ordre des photos (principale)

    def addPhoto(self, bien_id, url, principale=None):

        conn = self._getDbConnection()
        cursor =conn.cursor()
        try: 
            if principale is None:
                row = cursor.execute("SELECT COALESCE(MAX(principale) + 1,0) as next_principale FROM bien_photo WHERE bien_id= ?", (bien_id,)).fetchone()
                principale = row["next_principale"]
            cursor.execute("INSERT INTO bien_photo(bien_id,url, principale) VALUES(?,?,?)",(bien_id, url, principale))
            conn.commit()
        finally:            
            conn.close()

        # Suppression de toutes les photos d'un bien dans la base de données

    def deletePhoto(self, bien_id):
        conn = self._getDbConnection()
        cursor =conn.cursor()
        try: 
            cursor.execute("DELETE FROM bien_photo WHERE bien_id = ?", (bien_id,))
            conn.commit()
        finally:            
            conn.close()

        # Suppression d'une photo spécifique d'un bien dans la base de données

    def deletePhotoByUrl(self, bien_id, url):
        conn = self._getDbConnection()
        cursor =conn.cursor()
        try: 
            cursor.execute("DELETE FROM bien_photo WHERE bien_id = ? AND url = ?", (bien_id, url))
            conn.commit()
        finally:            
            conn.close()

        # Récupération d'un bien par son ID, avec ses photos et son adresse

    def _rowToBien(self,cursor,row):
        data = dict(row)
        data["photos"] = self._getPhotos(cursor, data["id"])
        data["adresse"] = self._getAdresse(cursor, data["id"])
        return Bien(data)

        # Ajouter un bien à la base de données, avec ses photos et son adresse

    def addBien(self, bien, photos=[], adresse=None):
        conn = self._getDbConnection()
        cursor = conn.cursor()
        try:
            cursor.execute('''
                INSERT INTO bien (titre, description, type, type_location, surface,
                                  nb_pieces, nb_chambres, loyer, charges,
                                  depot_garantie, disponible, date_disponibilite)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ? )
            ''', (
                bien.titre, bien.description, bien.type, bien.type_location,
                bien.surface, bien.nb_pieces, bien.nb_chambres, bien.loyer,
                bien.charges, bien.depot_garantie, bien.disponible,
                bien.date_disponibilite
            ))
            bien_id = cursor.lastrowid
            if photos:
                self._insertPhotos(cursor, bien_id, photos)
            
            if adresse:
                cursor.execute('''
                    INSERT INTO adresse (rue, ville, quartier, code_postal, pays, latitude, longitude, bien_id)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    adresse.get('rue'), adresse.get('ville'), adresse.get('quartier'),
                    adresse.get('code_postal'), adresse.get('pays', 'Cameroun'),
                    adresse.get('latitude'), adresse.get('longitude'), bien_id
                ))
            conn.commit()
            return bien_id
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            conn.close()

        # Recherche de biens dans la base de données en fonction de différents critères de filtrage (type, loyer, surface, etc.)

    def search(self, filters=None):
        conn = self._getDbConnection()
        cursor = conn.cursor()
        try:
            query = """
                SELECT bien.* FROM bien
                LEFT JOIN adresse ON adresse.bien_id = bien.id
                WHERE 1=1
            """
            params = []

            if filters:
                # filtres sur bien
                if filters.get('type'):
                    query += " AND bien.type = ?"
                    params.append(filters['type'])
                if filters.get('type_location'):
                    query += " AND bien.type_location = ?"
                    params.append(filters['type_location'])
                if filters.get('loyer_min'):
                    query += " AND bien.loyer >= ?"
                    params.append(filters['loyer_min'])
                if filters.get('loyer_max'):
                    query += " AND bien.loyer <= ?"
                    params.append(filters['loyer_max'])
                if filters.get('surface_min'):
                    query += " AND bien.surface >= ?"
                    params.append(filters['surface_min'])
                if filters.get('nb_chambres'):
                    query += " AND bien.nb_chambres >= ?"
                    params.append(filters['nb_chambres'])
                if filters.get('disponible') is not None:
                    query += " AND bien.disponible = ?"
                    params.append(filters['disponible'])

                # filtres sur adresse
                if filters.get('ville'):
                    query += " AND LOWER(adresse.ville) = LOWER(?)"
                    params.append(filters['ville'])
                if filters.get('quartier'):
                    query += " AND LOWER(adresse.quartier) = LOWER(?)"
                    params.append(filters['quartier'])

            rows = cursor.execute(query, params).fetchall()
            return [self._rowToBien(cursor, row) for row in rows]
        finally:
            conn.close()

        # Récupération d'un bien par son ID, avec ses photos et son adresse

    def getById(self, bien_id):
        conn = self._getDbConnection()
        cursor = conn.cursor()
        try:
            row = cursor.execute(
                "SELECT * FROM bien WHERE id = ?", (bien_id,)
            ).fetchone()
            if row is None:
                return None
            return self._rowToBien(cursor, row)
        finally:
            conn.close()

        # Mise à jour d'un bien dans la base de données, avec possibilité de mettre à jour ses photos et son adresse

    def update(self, bien, photos=None, adresse=None):
        conn = self._getDbConnection()
        cursor = conn.cursor()
        try:
            cursor.execute('''
                UPDATE bien SET
                    titre = ?, description = ?, type = ?, type_location = ?,
                    surface = ?, nb_pieces = ?, nb_chambres = ?, loyer = ?,
                    charges = ?, depot_garantie = ?, disponible = ?,
                    date_disponibilite = ?
                WHERE id = ?
            ''', (
                bien.titre, bien.description, bien.type, bien.type_location,
                bien.surface, bien.nb_pieces, bien.nb_chambres, bien.loyer,
                bien.charges, bien.depot_garantie, bien.disponible,
                bien.date_disponibilite, bien.id
            ))
            if photos is not None:
            # on supprime les anciennes
                cursor.execute("DELETE FROM bien_photo WHERE bien_id = ?", (bien.id,))
                # on insère les nouvelles
                self._insertPhotos(cursor, bien.id, photos)

            if adresse :
                cursor.execute('''
                    UPDATE adresse SET
                        rue = ?, ville = ?, quartier = ?, code_postal = ?,
                        pays = ?, latitude = ?, longitude = ?
                    WHERE bien_id = ?
                ''', (
                    adresse.get('rue'), adresse.get('ville'), adresse.get('quartier'),
                    adresse.get('code_postal'), adresse.get('pays', 'Cameroun'),
                    adresse.get('latitude'), adresse.get('longitude'), bien.id
                ))

            conn.commit()
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            conn.close()

        # Suppression d'un bien de la base de données, avec suppression de ses photos et de son adresse associées

    def delete(self, bien_id):
        conn = self._getDbConnection()
        cursor = conn.cursor()
        try:
            cursor.execute("DELETE FROM bien_photo WHERE bien_id = ?", (bien_id,))
            cursor.execute("DELETE FROM adresse WHERE bien_id = ?", (bien_id,))
            # cursor.execute("DELETE FROM bien_equipement WHERE bien_id = ?", (bien_id,))
            cursor.execute("DELETE FROM bien WHERE id = ?", (bien_id,))
            conn.commit()
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            conn.close()
    
        # Récupération de tous les biens de la base de données, avec leurs photos et leurs adresses associées

    def getAll(self):
        conn = self._getDbConnection()
        cursor = conn.cursor()
        try:
            rows = cursor.execute("SELECT * FROM bien").fetchall()
            return [self._rowToBien(cursor, row) for row in rows]
        finally:
            conn.close()