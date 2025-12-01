from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime, timedelta
import random
import faker
import psycopg2

fake = faker.Faker()

def get_conn():
    return psycopg2.connect(
        dbname="dbname",
        user="user",
        password="pwd",
        host="host",
        port="port"
    )

def generate_dim_abonne_and_offre(**context):
    conn = get_conn()
    cur = conn.cursor()
    offres = [
        (1,"Forfait Essentiel","Mensuel",10.00,12),
        (2,"Forfait Premium","Mensuel",20.00,24),
        (3,"Sans engagement","Prépayé",0.00,0),
    ]
    for o in offres:
        cur.execute("""INSERT INTO DIM_OFFRE VALUES (%s,%s,%s,%s,%s)
                       ON CONFLICT (ID_offre) DO NOTHING;""", o)

    for i in range(1,21):
        offre_id = random.choice([1,2,3])
        cur.execute("""
            INSERT INTO DIM_ABONNE (ID_abonne, MSISDN, Nom_client, Age, Sexe, Ville, Statut_client)
            VALUES (%s,%s,%s,%s,%s,%s,%s)
            ON CONFLICT (ID_abonne) DO NOTHING;
        """, (
            i,
            fake.msisdn(),
            fake.name(),
            random.randint(18,70),
            random.choice(['M','F']),
            fake.city(),
            "Actif"
        ))
        # On pourrait aussi stocker FK_offre dans une table de mapping abonné-offre
    conn.commit()
    cur.close()
    conn.close()

def generate_faits_cdr(**context):
    conn = get_conn()
    cur = conn.cursor()
    yesterday = (datetime.now() - timedelta(days=1)).date()
    id_temps = int(yesterday.strftime("%Y%m%d"))

    for i in range(1,101):
        service_id = random.randint(1,5)
        abonne_id = random.randint(1,20)
        offre_id = random.randint(1,3)
        appareil_id = random.randint(1,5)

        # Cohérence service → métriques
        if service_id == 1:  # Appel voix
            duree = random.randint(30,3600)
            volume = None
        elif service_id == 3:  # Data
            duree = None
            volume = random.randint(1000,1000000)
        else:  # SMS/MMS
            duree = random.randint(1,10)
            volume = random.randint(50,500)

        # Montant cohérent avec offre
        montant = 0.0
        if offre_id == 3:  # prépayé
            montant = round(random.uniform(0.1,5.0),2)
        elif service_id in [1,3] and random.random() < 0.2:  # hors forfait
            montant = round(random.uniform(1.0,10.0),2)

        cur.execute("""
            INSERT INTO FAITS_CDR (ID_CDR, FK_ID_abonne, FK_ID_service, FK_ID_offre, FK_ID_appareil, FK_ID_temps,
                                   Volume_octets, Duree_sec, Montant_facture_eur)
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s);
        """, (
            i, abonne_id, service_id, offre_id, appareil_id, id_temps,
            volume, duree, montant
        ))
    conn.commit()
    cur.close()
    conn.close()
