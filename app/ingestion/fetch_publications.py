import requests
import time
from app.config.settings import BASE_URL
from app.database.supabase_client import get_supabase


def extract_main_pdf(bills):
    """
    For each bill, fetch its publications and extract the first PDF download URL.
    Skips bills already present in the database.
    """
    supabase = get_supabase()
    results = []

    for bill in bills:
        bill_id = bill["billId"]

        # Skip bills already stored
        existing = (
            supabase.table("uk_bills_main")
            .select("bill_id")
            .eq("bill_id", bill_id)
            .execute()
        )
        if existing.data:
            continue

        try:
            response = requests.get(
                f"{BASE_URL}/Bills/{bill_id}/Publications",
                timeout=20,
            )
            response.raise_for_status()

            publications = response.json().get("publications", [])
            pdf_url = None

            for pub in publications:
                for file in pub.get("files", []):
                    if file.get("contentType") == "application/pdf":
                        pdf_url = (
                            f"{BASE_URL}/Publications/"
                            f"{pub['id']}/Documents/"
                            f"{file['id']}/Download"
                        )
                        break
                if pdf_url:
                    break

            if pdf_url:
                results.append({"bill": bill, "pdf_url": pdf_url})

            time.sleep(0.2)

        except Exception as e:
            print(f"Error fetching publications for bill {bill_id}: {e}")

    return results