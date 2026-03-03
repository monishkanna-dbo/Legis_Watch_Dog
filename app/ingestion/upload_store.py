import requests
import time
from app.config.settings import BUCKET_NAME
from app.database.supabase_client import get_supabase


def upload_and_store(bill_pdf_list):
    """
    Download each bill's PDF, upload to Supabase Storage (with upsert),
    and upsert the bill metadata into the database.
    """
    supabase = get_supabase()

    for item in bill_pdf_list:
        bill = item["bill"]
        pdf_url = item["pdf_url"]
        bill_id = bill["billId"]

        try:
            pdf = requests.get(pdf_url, timeout=40)
            pdf.raise_for_status()

            # Build a safe storage filename
            title = bill.get("shortTitle", f"bill_{bill_id}")
            safe = "".join(c for c in title if c.isalnum() or c in (" ", "_"))
            safe = safe.strip().replace(" ", "_")
            file_path = f"uk_bills/{safe}.pdf"

            # ✅ Upload to Supabase storage with upsert=true to handle re-runs gracefully
            supabase.storage.from_(BUCKET_NAME).upload(
                file_path,
                pdf.content,
                {"content-type": "application/pdf", "upsert": "true"},
            )

            public_url = supabase.storage.from_(BUCKET_NAME).get_public_url(file_path)

            # Safe field extraction
            current_stage = None
            sponsor_name = None

            if bill.get("currentStage"):
                current_stage = bill["currentStage"].get("stage")

            if bill.get("sponsors") and len(bill["sponsors"]) > 0:
                sponsor_name = bill["sponsors"][0].get("name")

            # Upsert into DB
            supabase.table("uk_bills_main").upsert(
                {
                    "bill_id": bill_id,
                    "title": bill.get("shortTitle"),
                    "introduced_date": bill.get("introducedDate"),
                    "current_stage": current_stage,
                    "sponsor": sponsor_name,
                    "pdf_storage_path": file_path,
                    "pdf_public_url": public_url,
                    "text_extracted": False,
                },
                on_conflict="bill_id",
            ).execute()

            print(f"Stored bill {bill_id}")
            time.sleep(0.2)

        except Exception as e:
            print(f"Upload error for bill {bill_id}: {e}")