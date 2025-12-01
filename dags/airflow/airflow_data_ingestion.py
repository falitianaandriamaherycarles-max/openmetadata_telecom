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

# DIM_TEMPS
def generate_dim_temps(**context):
    conn = get_conn()
    cur = conn.cursor()
    yesterday = (datetime.now() - timedelta(days=1)).date()
    trimestre = f"T{((yesterday.month-1)//3)+1}"
    cur.execute("""
        INSERT INTO DIM_TEMPS (ID_temps, Jour, Mois, Trimestre, Annee)
        VALUES (%s, %s, %s, %s, %s)
        ON CONFLICT (ID_temps) DO NOTHING;
    """, (
        int(yesterday.strftime("%Y%m%d")),
        yesterday.day,
        yesterday.strftime("%B"),
        trimestre,
        yesterday.year
    ))
    conn.commit()
    cur.close()
    conn.close()

# DIM_SERVICE
def generate_dim_service(**context):
    conn = get_conn()
    cur = conn.cursor()
    for i in range(1, 6):
        cur.execute("""
            INSERT INTO DIM_SERVICE (ID_service, Type_communication, Categorie, Description, Facturable_hors_forfait)
            VALUES (%s, %s, %s, %s, %s)
            ON CONFLICT (ID_service) DO NOTHING;
        """, (
            i,
            random.choice(["Appel voix","SMS","Data","Roaming","MMS","Hotspot"]),
            random.choice(["Téléphonie","Messagerie","Internet","International"]),
            fake.sentence(),
            random.choice([True, False])
        ))
    conn.commit()
    cur.close()
    conn.close()

# DIM_OFFRE
def generate_dim_offre(**context):
    conn = get_conn()
    cur = conn.cursor()
    for i in range(1, 4):
        cur.execute("""
            INSERT INTO DIM_OFFRE (ID_offre, Nom_offre_commerciale, Type_facturation, Prix_mensuel_eur, Engagement_mois)
            VALUES (%s, %s, %s, %s, %s)
            ON CONFLICT (ID_offre) DO NOTHING;
        """, (
            i,
            f"Forfait {fake.word().capitalize()}",
            random.choice(["Mensuel","Prépayé"]),
            round(random.uniform(5,50),2),
            random.choice([0,12,24])
        ))
    conn.commit()
    cur.close()
    conn.close()

# DIM_APPAREIL
def generate_dim_appareil(**context):
    conn = get_conn()
    cur = conn.cursor()
    for i in range(1, 6):
        cur.execute("""
            INSERT INTO DIM_APPAREIL (ID_appareil, IMEI, Marque, Modele, Type_technologie)
            VALUES (%s, %s, %s, %s, %s)
            ON CONFLICT (ID_appareil) DO NOTHING;
        """, (
            i,
            fake.imei(),
            random.choice(["Samsung","Apple","Huawei","Xiaomi","Nokia","Oppo"]),
            fake.word().capitalize(),
            random.choice(["2G","3G","4G","5G"])
        ))
    conn.commit()
    cur.close()
    conn.close()

# DIM_ABONNE
def generate_dim_abonne(**context):
    conn = get_conn()
    cur = conn.cursor()
    for i in range(1, 21):
        cur.execute("""
            INSERT INTO DIM_ABONNE (ID_abonne, MSISDN, Nom_client, Age, Sexe, Ville, Statut_client)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            ON CONFLICT (ID_abonne) DO NOTHING;
        """, (
            i,
            fake.msisdn(),
            fake.name(),
            random.randint(18,70),
            random.choice(['M','F']),
            fake.city(),
            random.choice(['Actif','Résilié'])
        ))
    conn.commit()
    cur.close()
    conn.close()

# FAITS_CDR
def generate_faits_cdr(**context):
    conn = get_conn()
    cur = conn.cursor()
    yesterday = (datetime.now() - timedelta(days=1)).date()
    id_temps = int(yesterday.strftime("%Y%m%d"))
    for i in range(1, 101):
        cur.execute("""
            INSERT INTO FAITS_CDR (ID_CDR, FK_ID_abonne, FK_ID_service, FK_ID_offre, FK_ID_appareil, FK_ID_temps,
                                   Volume_octets, Duree_sec, Montant_facture_eur)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s);
        """, (
            i,
            random.randint(1,20),
            random.randint(1,5),
            random.randint(1,3),
            random.randint(1,5),
            id_temps,
            random.randint(1000,1000000),
            random.randint(30,3600),
            round(random.uniform(0.5,20.0),2)
        ))
    conn.commit()
    cur.close()
    conn.close()

default_args = {
    'owner': 'telecom_team',
    'depends_on_past': False,
    'start_date': datetime(2025, 12, 1),
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
}

with DAG(
    'telecom_cdr_ingestion_random',
    default_args=default_args,
    description='Ingestion quotidienne J-1 avec données random pour toutes les tables',
    schedule_interval='0 6 * * *',
    catchup=False,
) as dag:

    t_temps = PythonOperator(task_id='generate_dim_temps', python_callable=generate_dim_temps)
    t_service = PythonOperator(task_id='generate_dim_service', python_callable=generate_dim_service)
    t_offre = PythonOperator(task_id='generate_dim_offre', python_callable=generate_dim_offre)
    t_appareil = PythonOperator(task_id='generate_dim_appareil', python_callable=generate_dim_appareil)
    t_abonne = PythonOperator(task_id='generate_dim_abonne', python_callable=generate_dim_abonne)
    t_faits = PythonOperator(task_id='generate_faits_cdr', python_callable=generate_faits_cdr)

    [t_temps, t_service, t_offre, t_appareil, t_abonne] >> t_faits
