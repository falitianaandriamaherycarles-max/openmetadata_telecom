import psycopg2

def create_tables_postgres():
   
    DB_NAME = "dwh"
    DB_USER = "votre_utilisateur"
    DB_PASS = "votre_mot_de_passe"
    DB_HOST = "localhost" # ou l'adresse IP de votre serveur
    
    conn = None
    try:
        conn = psycopg2.connect(dbname=DB_NAME, user=DB_USER, password=DB_PASS, host=DB_HOST)
        cursor = conn.cursor()
        print(f"Connecté à la base de données PostgreSQL : {DB_NAME}")

      
        create_table_queries = [
            """
            CREATE IF NOT EXISTS TABLE DIM_TEMPS (
                ID_temps INT PRIMARY KEY,
                Jour INT NOT NULL,
                Mois VARCHAR(20) NOT NULL,
                Trimestre VARCHAR(5) NOT NULL,
                Annee INT NOT NULL
            );
            """,
            """
            CREATE IF NOT EXISTS TABLE DIM_SERVICE (
                ID_service INT PRIMARY KEY,
                Type_communication VARCHAR(50) NOT NULL,
                Categorie VARCHAR(50) NOT NULL,
                Description TEXT,
                Facturable_hors_forfait BOOLEAN NOT NULL
            );
            """,
            """
            CREATE IF NOT EXISTS TABLE DIM_OFFRE (
                ID_offre INT PRIMARY KEY,
                Nom_offre_commerciale VARCHAR(100) NOT NULL,
                Type_facturation VARCHAR(50) NOT NULL,
                Prix_mensuel_eur NUMERIC(10, 2) NOT NULL,
                Engagement_mois INT NOT NULL
            );
            """,
            """
            CREATE IF NOT EXISTS TABLE DIM_APPAREIL (
                ID_appareil INT PRIMARY KEY,
                IMEI VARCHAR(15) NOT NULL UNIQUE,
                Marque VARCHAR(50) NOT NULL,
                Modele VARCHAR(50) NOT NULL,
                Type_technologie VARCHAR(10) NOT NULL
            );
            """,
            """
            CREATE IF NOT EXISTS TABLE DIM_ABONNE (
                ID_abonne INT PRIMARY KEY,
                MSISDN VARCHAR(15) NOT NULL UNIQUE,
                Nom_client VARCHAR(100) NOT NULL,
                Age INT,
                Sexe CHAR(1),
                Ville VARCHAR(50),
                Statut_client VARCHAR(20) NOT NULL
            );
            """,
            """
            CREATE IF NOT EXISTS TABLE FAITS_CDR (
                ID_CDR INT PRIMARY KEY,
                FK_ID_abonne INT NOT NULL,
                FK_ID_service INT NOT NULL,
                FK_ID_offre INT NOT NULL,
                FK_ID_appareil INT NOT NULL,
                FK_ID_temps INT NOT NULL,
                Volume_octets BIGINT,
                Duree_sec INT,
                Montant_facture_eur NUMERIC(10, 2),
                
                FOREIGN KEY (FK_ID_abonne) REFERENCES DIM_ABONNE(ID_abonne),
                FOREIGN KEY (FK_ID_service) REFERENCES DIM_SERVICE(ID_service),
                FOREIGN KEY (FK_ID_offre) REFERENCES DIM_OFFRE(ID_offre),
                FOREIGN KEY (FK_ID_appareil) REFERENCES DIM_APPAREIL(ID_appareil),
                FOREIGN KEY (FK_ID_temps) REFERENCES DIM_TEMPS(ID_temps)
            );
            """,
            """
            CREATE OR REPLACE VIEW V_CDR_DETAIL AS
                SELECT 
                    f.ID_CDR,
                    a.MSISDN,
                    a.Nom_client,
                    s.Type_communication,
                    s.Categorie,
                    o.Nom_offre_commerciale,
                    o.Prix_mensuel_eur,
                    ap.Marque,
                    ap.Modele,
                    t.Jour,
                    t.Mois,
                    t.Trimestre,
                    t.Annee,
                    f.Volume_octets,
                    f.Duree_sec,
                    f.Montant_facture_eur
                FROM FAITS_CDR f
                JOIN DIM_ABONNE a   ON f.FK_ID_abonne = a.ID_abonne
                JOIN DIM_SERVICE s  ON f.FK_ID_service = s.ID_service
                JOIN DIM_OFFRE o    ON f.FK_ID_offre = o.ID_offre
                JOIN DIM_APPAREIL ap ON f.FK_ID_appareil = ap.ID_appareil
                JOIN DIM_TEMPS t    ON f.FK_ID_temps = t.ID_temps;
            """,
            """
            CREATE OR REPLACE VIEW V_FACTURATION_PAR_ABONNE AS
                SELECT 
                    a.ID_abonne,
                    a.MSISDN,
                    a.Nom_client,
                    COUNT(f.ID_CDR) AS nb_cdr,
                    SUM(f.Montant_facture_eur) AS montant_total
                FROM FAITS_CDR f
                JOIN DIM_ABONNE a ON f.FK_ID_abonne = a.ID_abonne
                GROUP BY a.ID_abonne, a.MSISDN, a.Nom_client;
            """,
            """
                CREATE OR REPLACE VIEW V_USAGE_PAR_SERVICE AS
                    SELECT 
                        s.Type_communication,
                        COUNT(f.ID_CDR) AS nb_cdr,
                        AVG(f.Volume_octets) AS volume_moyen,
                        AVG(f.Duree_sec) AS duree_moyenne,
                        SUM(f.Montant_facture_eur) AS revenu_total
                    FROM FAITS_CDR f
                    JOIN DIM_SERVICE s ON f.FK_ID_service = s.ID_service
                    GROUP BY s.Type_communication;
            """,
            """
                CREATE OR REPLACE VIEW V_REVENUS_PAR_OFFRE AS
                    SELECT 
                        o.Nom_offre_commerciale,
                        COUNT(f.ID_CDR) AS nb_cdr,
                        SUM(f.Montant_facture_eur) AS revenu_total
                    FROM FAITS_CDR f
                    JOIN DIM_OFFRE o ON f.FK_ID_offre = o.ID_offre
                    GROUP BY o.Nom_offre_commerciale;
            """
        ]

        for query in create_table_queries:
            cursor.execute(query)
        
        conn.commit()
        print("Toutes les tables ont été créées avec succès dans 'dwh'.")

    except psycopg2.Error as e:
        print(f"Une erreur PostgreSQL est survenue : {e}")
        if conn:
            conn.rollback()
    finally:
        if conn:
            conn.close()
            print("Connexion fermée.")

if __name__ == '__main__':
    
    create_tables_postgres()
