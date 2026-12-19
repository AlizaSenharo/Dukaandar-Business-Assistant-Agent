
# Frontend Integration Requirements

## Project
Dukaandar Business Assistant Agent

## Purpose
This document defines the JSON structure that the AI parser/controller should return to the Streamlit frontend.

## Parser response structure

The parser should return a dictionary containing:

- `entries`: a list of transaction objects.
- `raw_text`: the original user input.

Example:

```json
{
  "entries": [
    {
      "type": "sale",
      "item": "chawal",
      "quantity": 5,
      "unit": "kg",
      "amount": 1200,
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
  "raw_text": "aaj 5 kilo chawal 1200 mein beche"
}
```

## Supported transaction types

The `type` field must use one of these values:

- `sale`
- `kharcha`
- `kharidari`
- `udhaar`
- `udhaar_wapsi`
- `unknown` for messages that are not recognized as transactions.

## Entry fields

| Field | Type | Description |
|---|---|---|
| type | string | Transaction type |
| item | string or null | Product or expense description |
| quantity | number or null | Quantity |
| unit | string or null | kg, L, pkt, dozen, etc. |
| amount | number or null | Total transaction amount |
| customer | string or null | Customer name |
| category | string or null | Expense or transaction category |
| supplier | string or null | Supplier name |
| unit_cost | number or null | Cost per unit, when explicitly known |
| date | string or null | Transaction date, when known |
| needs_followup | boolean | Whether the user must clarify or confirm |
| followup_question | string or null | Question to ask the user |
| warnings | array | Validation warnings |

## Frontend behaviour

### 1. Multiple entries
If the user enters one message containing multiple transactions, display each object in `entries` as a separate transaction card.

### 2. Missing information
If `needs_followup` is true:

- Show the `followup_question`.
- Allow the user to provide missing information.
- Do not save an incomplete transaction as confirmed.

### 3. Warnings
If `warnings` contains one or more messages:

- Display the warning clearly.
- Ask the user to review the transaction.
- Do not silently ignore stock or balance warnings.

### 4. Unknown messages
If the parser returns an `unknown` entry, explain that the message was not understood as a business transaction.

### 5. Confirmation
Show the parsed transaction details to the user before saving. Save only after explicit confirmation.

## Important rules

- `amount` and `unit_cost` must remain separate.
- Missing optional fields should be `null`, not guessed.
- `entries` must always be a list.
- `warnings` must always be a list.
- `needs_followup` must always be a boolean.
- Keep the original message in `raw_text`.

## Integration note

The frontend should use the same field names as the backend schema. Any changes to field names or types must be agreed with the AI parser developer and backend developer before integration.
