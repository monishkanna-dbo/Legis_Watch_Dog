import sys
from pathlib import Path
from datetime import datetime, timedelta
from airflow import DAG
from airflow.decorators import task

sys.path.insert(0, str(Path(__file__).parent.parent))

from app.ingestion.fetch_bills import get_latest_bills
from app.ingestion.fetch_publications import extract_main_pdf
from app.ingestion.upload_store import upload_and_store
from app.processing.pdf_extractor import extract_pdf_text
from app.processing.summarizer_groq import generate_summary_groq
from app.processing.industry_tagger import generate_industry_tags
from app.processing.embeddings_generator import generate_embeddings

DEFAULT_ARGS = {
    "owner": "airflow",
    "retries": 2,
    "retry_delay": timedelta(minutes=2),
}

with DAG(
    dag_id="uk_bills_pipeline",
    default_args=DEFAULT_ARGS,
    start_date=datetime(2026, 1, 1),
    schedule_interval="@daily",   # ✅ production ready
    catchup=False,
    tags=["uk_parliament"],
) as dag:

    @task
    def fetch_bills_task():
        return get_latest_bills()

    @task
    def extract_publications_task(bills):
        return extract_main_pdf(bills)

    @task
    def store_task(bill_data):
        upload_and_store(bill_data)
        return "stored"

    @task
    def extract_text_task(_):
        extract_pdf_text()
        return "text_extracted"

    @task
    def summarize_task(_):
        generate_summary_groq()
        return "summarized"

    @task
    def tag_task(_):
        generate_industry_tags()
        return "tagged"

    @task
    def embed_task(_):
        generate_embeddings()
        return "embedded"

    # Task chaining
    bills = fetch_bills_task()
    publications = extract_publications_task(bills)
    stored = store_task(publications)
    extracted = extract_text_task(stored)
    summarized = summarize_task(extracted)
    tagged = tag_task(summarized)
    embedded = embed_task(tagged)