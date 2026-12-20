import os
import json
from google import genai
from dotenv import load_dotenv
load_dotenv()

MODEL_NAME = "gemini-3.5-flash-lite"

TRANSACTION_TYPES = [
    "sale",
    "kharcha",
    "kharidari",
    "udhaar",
    "udhaar_wapsi"
]


def get_client():
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
      raise valueError("GEMINI_API_KEY is not configured.") 
    return genai.Client(api_key=api_key)

def extract_transaction(user_text: str) -> dict:
    if not user_text or not user_text.strip():
        raise ValueError("Transaction text cannot be empty.")

    prompt = f"""
You are an AI transaction parser for Pakistani shopkeepers.

Understand Urdu, Roman Urdu and English.

Convert the shopkeeper's message into the JSON format below.

{{
  "entries": [
    {{
      "type": "sale",
      "item": null,
      "quantity": null,
      "unit": null,
      "amount": null,
      "customer": null,
      "category": null,
      "supplier": null,
      "unit_cost": null,
      "date": null
    }}
  ],
  "needs_follow_up": false,
  "follow_up_question": null,
  "confidence": 0.0,
  "raw_text": ""
}}

Allowed types:
sale, kharcha, kharidari, udhaar, udhaar_wapsi.

Rules:
1. Return valid JSON only.
2. Optional unavailable fields must be null.
3. Keep amount and unit_cost separate.
4. Never calculate profit, stock or customer balances.
5. Never invent missing amounts or quantities.
6. Preserve the original sentence in raw_text.
7. Use multiple entries if multiple transactions are mentioned.
8. Set needs_follow_up true if essential information is missing.
9. Ask a short clarification question in Urdu/Roman Urdu.
10. Repayment must be udhaar_wapsi, not sale.
11. A purchase cost must not be confused with unit_cost.
12. If the message is not a transaction, ask for clarification.

Examples:

"Aaj 5 kilo chawal 1200 mein beche"
Sale, chawal, quantity 5, unit kg, amount 1200.

"Bijli ka bill 3500 diya"
Kharcha, category bijli, amount 3500.

"Ali ko 2 kilo cheeni udhaar di 400 ki"
Udhaar, customer Ali, cheeni, quantity 2,
unit kg, amount 400.

"Ali ne 200 wapas diye"
Udhaar_wapsi, customer Ali, amount 200.

"10 kilo cheeni 1500 mein mangwai"
Kharidari, cheeni, quantity 10, unit kg,
amount 1500.

Shopkeeper message:
{user_text}
"""

    client = get_client()

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt,
        config={
            "response_mime_type": "application/json"
        }
    )

    try:
        result = json.loads(response.text)
    except (json.JSONDecodeError, TypeError):
        raise ValueError("AI returned invalid JSON.")

    result["raw_text"] = user_text

    return result
