from io import BytesIO
import pdfplumber
from app.config.settings import BUCKET_NAME
from app.database.supabase_client import get_supabase
from app.utils.text_cleaner import clean_text


def extract_pdf_text():
    """
    For all bills where text has not yet been extracted, download the PDF from
    Supabase Storage, extract its text with pdfplumber, clean it, and store it.
    """
    supabase = get_supabase()

    bills = (
        supabase.table("uk_bills_main")
        .select("*")
        .eq("text_extracted", False)
        .execute()
    )

    for bill in bills.data or []:
        try:
            pdf_bytes = supabase.storage.from_(BUCKET_NAME).download(
                bill["pdf_storage_path"]
            )

            with pdfplumber.open(BytesIO(pdf_bytes)) as pdf:
                full_text = "\n".join(
                    page.extract_text() or "" for page in pdf.pages
                )

            cleaned = clean_text(full_text)

            supabase.table("uk_bills_main").update(
                {"full_text": cleaned, "text_extracted": True}
            ).eq("bill_id", bill["bill_id"]).execute()

        except Exception as e:
            print(f"Extraction error for bill {bill['bill_id']}: {e}")