import time
from groq import Groq
from airflow.models import Variable
from app.config.settings import GROQ_MODEL
from app.database.supabase_client import get_supabase


def generate_summary_groq():
    """
    Generate plain-English summaries for all bills that have extracted text
    but no summary yet. Processes in batches of 10 to respect rate limits.
    """
    client = Groq(api_key=Variable.get("GROQ_API_KEY"))
    supabase = get_supabase()

    while True:
        bills = (
            supabase.table("uk_bills_main")
            .select("bill_id, full_text")
            .eq("text_extracted", True)
            .is_("summary", None)
            .limit(10)
            .execute()
        )

        if not bills.data:
            break  # All pending bills have been summarized

        for bill in bills.data:
            try:
                # ✅ Guard against empty or missing text
                text = (bill.get("full_text") or "").strip()[:12000]
                if not text:
                    print(f"Skipping bill {bill['bill_id']}: no text available")
                    # Mark with a placeholder so it is not retried endlessly
                    supabase.table("uk_bills_main").update(
                        {"summary": "N/A – no text extracted"}
                    ).eq("bill_id", bill["bill_id"]).execute()
                    continue

                response = client.chat.completions.create(
                    model=GROQ_MODEL,
                    messages=[
                        {
                            "role": "system",
                            "content": "You are a legal policy analyst.",
                        },
                        {
                            "role": "user",
                            "content": (
                                "Summarize this UK Parliament bill in plain English.\n\n"
                                "Include:\n"
                                "- Short summary\n"
                                "- Key changes\n"
                                "- Who is affected\n"
                                "- Business impact\n"
                                "- Important dates\n\n"
                                f"{text}"
                            ),
                        },
                    ],
                    temperature=0.3,
                )

                summary = response.choices[0].message.content.strip()

                supabase.table("uk_bills_main").update(
                    {"summary": summary}
                ).eq("bill_id", bill["bill_id"]).execute()

                time.sleep(2)  # Respect Groq rate limits

            except Exception as e:
                print(f"Groq summarization error for bill {bill['bill_id']}: {e}")