import json
import os
from google import genai

MODEL_NAME = "gemini-2.5-flash"

SYSTEM_PROMPT = """
You are the transaction parser for Dukaandar,
a business assistant for Pakistani shopkeepers.

Understand Roman Urdu, Urdu and English.

Return ONLY valid JSON in this exact structure:

{
  "entries": [
    {
      "type": "sale",
      "item": null,
      "quantity": null,
      "unit": null,
      "amount": null,
      "customer": null,
      "category": null,
      "supplier": null,
      "unit_cost": null,
      "date": null,
      "needs_followup": false,
      "followup_question": null,
      "warnings": []
    }
  ],
  "raw_text": ""
}

Allowed types:
sale, kharcha, kharidari, udhaar, udhaar_wapsi, unknown.

Rules:
1. Return one entry for each separate transaction.
2. Never merge two different transactions.
3. Never invent missing values.
4. Missing values must be null.
5. amount is the total transaction amount.
6. unit_cost is the cost of one unit only when explicitly stated.
7. Never calculate amount or unit_cost.
8. quantity and amount must be numbers, not strings.
9. Commas in amounts are thousands separators.
   Example: 4,200 means 4200.
10. Do not copy quantity into amount.
11. If amount is missing, keep it null.
12. For udhaar, customer is the person receiving credit.
13. For udhaar_wapsi, customer is the person returning money.
14. Remove honorifics such as bhai, baji, khala and Mrs
    from customer names.
15. If essential information is missing, set
    needs_followup to true and ask a short question.
16. For a normal greeting or unrelated text, return
    one entry with type unknown.
17. warnings must always be a list of strings.
18. raw_text must be the original input.
19. Do not include Markdown or explanations.
20. Do not add extra keys.
"""


def extract_transaction(raw_text: str) -> dict:
    if not isinstance(raw_text, str) or not raw_text.strip():
        raise ValueError("Please enter some text.")

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise RuntimeError(
            "GEMINI_API_KEY is not configured."
        )

    client = genai.Client(api_key=api_key)

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=(
            SYSTEM_PROMPT
            + "\n\nShopkeeper message:\n"
            + raw_text
        )
    )

    response_text = (response.text or "").strip()

    if response_text.startswith("```"):
        response_text = response_text.replace(
            "```json", "", 1
        )
        response_text = response_text.replace(
            "```", ""
        ).strip()

    try:
        result = json.loads(response_text)
    except json.JSONDecodeError as exc:
        raise ValueError(
            "AI returned invalid JSON."
        ) from exc

    if not isinstance(result, dict):
        raise ValueError(
            "AI response must be a JSON object."
        )

    return result
