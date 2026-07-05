from airflow import DAG
from airflow.operators.bash import BashOperator
from airflow.utils.dates import days_ago
from datetime import timedelta

# Define default arguments
default_args = {
    'owner': 'data_engineering_team',
    'depends_on_past': False,
    'email_on_failure': False,
    'email_on_retry': False,
    'retries': 5,
    'retry_delay': timedelta(minutes=2),
}

# Instantiate the DAG
with DAG(
    'nearshoring_geospatial_pipeline',
    default_args=default_args,
    description='ETL pipeline for Mexico Nearshoring Infrastructure Analysis',
    schedule_interval='@monthly', # Run monthly
    start_date=days_ago(1),
    catchup=False,
    tags=['nearshoring', 'geospatial', 'etl'],
) as dag:

    # ==========================================
    # BRONZE LAYER: Extract Data from APIs
    # ==========================================
    # Note: the paths assume the Airflow working directory is mapped to the project root
    
    extract_world_bank = BashOperator(
        task_id='extract_world_bank',
        bash_command='python /opt/airflow/src/extractors/world_bank_extractor.py ',
    )

    extract_inegi_denue = BashOperator(
        task_id='extract_inegi_denue',
        bash_command='python /opt/airflow/src/extractors/inegi_denue_extractor.py ',
    )

    extract_ookla = BashOperator(
        task_id='extract_ookla',
        bash_command='python /opt/airflow/src/extractors/ookla_extractor.py ',
    )

    # ==========================================
    # SILVER LAYER: Clean and Format Data
    # ==========================================
    
    transform_silver = BashOperator(
        task_id='transform_silver',
        bash_command='python /opt/airflow/src/transformation/silver_layer.py ',
    )

    # ==========================================
    # GOLD LAYER: Spatial Joins & PostGIS Load
    # ==========================================
    
    transform_gold = BashOperator(
        task_id='transform_gold',
        bash_command='python /opt/airflow/src/transformation/gold_layer.py ',
    )

    # Define task dependencies
    # Extractors can run in parallel
    [extract_world_bank, extract_inegi_denue, extract_ookla] >> transform_silver
    
    # Silver must finish before Gold
    transform_silver >> transform_gold
