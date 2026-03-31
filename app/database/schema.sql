 CREATE TABLE IF NOT EXISTS bien (
            id               INTEGER PRIMARY KEY AUTOINCREMENT,
            titre            TEXT NOT NULL,
            description      TEXT,
            type             TEXT NOT NULL,
            -- type : 'appartement' | 'maison' | 'studio' | 'villa' | 'chambre'
            type_location    TEXT NOT NULL DEFAULT 'longue_duree',
            -- type_location : 'longue_duree' | 'courte_duree'
            surface          REAL,
            nb_pieces        INTEGER,
            nb_chambres      INTEGER,
            loyer            REAL NOT NULL,
            charges          REAL DEFAULT 0,
            depot_garantie   REAL DEFAULT 0,
            disponible       INTEGER NOT NULL DEFAULT 1,  -- 1 = oui, 0 = non
            date_disponibilite TEXT
            -- id_proprietaire  INTEGER NOT NULL,
            -- FOREIGN KEY (id_proprietaire) REFERENCES utilisateur(id)
        );

         CREATE TABLE IF NOT EXISTS adresse (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            rue          TEXT,
            ville        TEXT NOT NULL,
            quartier     TEXT,
            code_postal  TEXT,
            pays         TEXT NOT NULL DEFAULT 'Cameroun',
            latitude     REAL,
            longitude    REAL,
            bien_id      INTEGER NOT NULL UNIQUE,
            FOREIGN KEY (bien_id) REFERENCES bien(id)
        );

         CREATE TABLE IF NOT EXISTS bien_photo (
            id       INTEGER PRIMARY KEY AUTOINCREMENT,
            url      TEXT NOT NULL,
            principale INTEGER DEFAULT 0,  -- 1 = photo de couverture
            bien_id  INTEGER NOT NULL,
            FOREIGN KEY (bien_id) REFERENCES bien(id)
        );