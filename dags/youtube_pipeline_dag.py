import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime, timedelta
from youtube_client import YouTubeClient
from pyspark_processor import PySparkProcessor

postgres_host = os.getenv("POSTGRES_HOST", "postgres")
postgres_port = os.getenv("POSTGRES_PORT", "5432")
postgres_db = os.getenv("POSTGRES_DB", "youtube_db")
postgres_user = os.getenv("POSTGRES_USER", "youtube_user")
postgres_password = os.getenv("POSTGRES_PASSWORD", "youtube_pass")

jdbc_url = f"jdbc:postgresql://{postgres_host}:{postgres_port}/{postgres_db}"

default_args = {
    "owner": "you",
    "depends_on_past": False,
    "retries": 1,
    "retry_delay": timedelta(minutes=5)
}

with DAG(
    dag_id="youtube_pipeline",
    default_args=default_args,
    start_date=datetime(2025, 1, 1),
    schedule="@daily",
    catchup=False,
    max_active_runs=1
) as dag:

    def task_extract(**kwargs):
        api_key = os.getenv("YOUTUBE_API_KEY")
        channel_id = os.getenv("YOUTUBE_CHANNEL_ID")

        client = YouTubeClient(api_key)
        print("Fetching YouTube data...")
        videos = client.get_videos_stats(
            client.list_videos_for_channel(channel_id, max_results=50)
        )
        os.makedirs("/opt/airflow/data/raw", exist_ok=True)
        client.save_csv(videos, "/opt/airflow/data/raw/videos.csv")
        print(f"Saved {len(videos)} videos to CSV")

        channel_info = client.get_channel_stats(channel_id)
        client.save_json(channel_info, "/opt/airflow/data/raw/channel.json")
        print("Saved channel info")

    def task_transform(**kwargs):
        proc = PySparkProcessor(master="local[*]")
        df = proc.load_raw_csv("/opt/airflow/data/raw/videos.csv")
        df_clean = proc.clean_and_transform(df)
        proc.save_to_postgres(
            df_clean,
            jdbc_url=jdbc_url,
            table_name="youtube_videos",
            user=postgres_user,
            password=postgres_password
        )
        print("Data loaded into Postgres successfully")

    extract = PythonOperator(task_id="extract", python_callable=task_extract)
    transform = PythonOperator(task_id="transform", python_callable=task_transform)

    extract >> transform
