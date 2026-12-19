
# Dukaandar AI Parser — Issues Report

## Project
Dukaandar Business Assistant Agent

## Purpose
This document records parser problems and the expected improvements identified through the 98 test cases in `test_cases.json`.

## Main issues to address

| Area | Test cases | Required behaviour |
|---|---|---|
| Roman Urdu variations | T003, T007, T016 | Understand common sale phrases such as "diya", "beda" and "gaya". |
| Quantity extraction | T008, T009 | Convert "half kilo" and "aadha kilo" to 0.5. |
| Item extraction | T012–T018 | Extract common products including namak, anday, biscuit and shampoo. |
| Expense extraction | T022–T031 | Extract expense descriptions such as rent, gas, transport and salary. |
| Comma-separated amounts | T032 | Parse 4,200 as 4200, not 200. |
| Customer names | T035–T044 | Keep the actual customer name; do not treat bhai, baji, khala or honorifics as the name. |
| Udhaar repayment | T045–T054 | Recognize repayment phrases such as "wapas diye", "ada kar diye" and "de diye". |
| Purchase extraction | T059–T064 | Recognize cooking oil, surf, supplier purchases and other purchase phrases. |
| Missing information | T065–T074 | Set `needs_followup` to true and ask a useful question. Never invent missing amounts or quantities. |
| Spelling variations | T075–T082 | Normalize common spelling variations such as chaawal/chawl, chini/cheni and aata/atta. |
| Urdu script | T083–T092 | Support Urdu-script input and normalize extracted values. |
| Multiple transactions | T093 | Split one message into two separate entries. |
| Non-transaction input | T094 | Return `unknown` or a clearly unrecognized result. |
| Suspicious amount | T095 | Flag an unusually high amount for confirmation. |
| Balance validation | T096 | Compare repayment with the customer's outstanding balance. |
| Stock validation | T097 | Compare requested sale quantity with available stock. |
| Number words | T098 | Convert "paanch" to 5 and "barah sau" to 1200. |

## Required parser behaviour

1. Do not invent values that are not present in the user's message.
2. Keep `amount` separate from `unit_cost`.
3. Return multiple transactions in the `entries` array.
4. Use `null` for genuinely missing optional values.
5. Set `needs_followup` when important information is missing or requires confirmation.
6. Provide a useful `followup_question` when clarification is needed.
7. Keep warnings in a `warnings` list.
8. Normalize common Roman Urdu spelling variations.
9. Preserve the original input in `raw_text`.

## Important integration dependencies

Some checks cannot be completed by the language parser alone:

- T096 requires the customer's current outstanding balance.
- T097 requires current inventory/stock information.
- T095 may require a configurable unusual-amount threshold.

These checks should be handled by the controller or backend validation layer.

## Status

This is an issue-tracking document, not proof that all issues have been fixed. Update it after running the test suite and reviewing actual results.
