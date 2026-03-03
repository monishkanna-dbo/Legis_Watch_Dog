import json
import re
import time
from groq import Groq
from airflow.models import Variable
from app.config.settings import GROQ_MODEL
from app.database.supabase_client import get_supabase


def generate_industry_tags():
    """
    Generate snake_case industry tags for all summarized bills that have not
    yet been tagged. Strips markdown fences from Groq's response before parsing.
    Processes in batches of 10 to respect rate limits.
    """
    client = Groq(api_key=Variable.get("GROQ_API_KEY"))
    supabase = get_supabase()

    while True:
        bills = (
            supabase.table("uk_bills_main")
            .select("bill_id, summary")
            .is_("industry_tags", None)
            .not_.is_("summary", None)
            .limit(10)
            .execute()
        )

        if not bills.data:
            break  # All pending bills have been tagged

        for bill in bills.data:
            try:
                response = client.chat.completions.create(
                    model=GROQ_MODEL,
                    messages=[
                        {
                            "role": "system",
                            "content": "Return only a JSON array of snake_case industry tags. "
                                       "No markdown fences, no explanation — just the raw JSON array.",
                        },
                        {"role": "user", "content": bill["summary"]},
                    ],
                    temperature=0,
                )

                raw = response.choices[0].message.content.strip()

                # ✅ Strip markdown code fences before parsing
                raw = re.sub(r"```(?:json)?", "", raw).strip().rstrip("```").strip()

                tags = json.loads(raw)

                # Ensure we always store a list
                if not isinstance(tags, list):
                    raise ValueError(f"Expected a list, got {type(tags)}")

                supabase.table("uk_bills_main").update(
                    {"industry_tags": tags}
                ).eq("bill_id", bill["bill_id"]).execute()

                time.sleep(2)  # Respect Groq rate limits

            except Exception as e:
                print(f"Tagging error for bill {bill['bill_id']}: {e}")