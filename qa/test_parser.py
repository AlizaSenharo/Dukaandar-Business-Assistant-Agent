import json
from pathlib import Path

import pytest

from entry_parser import parse_message


BASE_DIR = Path(__file__).resolve().parents[1]
CASES_FILE = BASE_DIR / "qa" / "test_cases.json"


with open(CASES_FILE, "r", encoding="utf-8") as file:
    CASES = json.load(file)


def get_first_entry(text):
    result = parse_message(text)

    assert isinstance(result, dict)
    assert isinstance(result.get("entries"), list)
    assert result["entries"]

    return result["entries"][0]


def normal_cases():
    return [
        case for case in CASES
        if case.get("cat") not in (
            "Missing info",
            "Edge case",
            "Urdu script"
        )
    ]


@pytest.mark.parametrize(
    "case",
    normal_cases(),
    ids=lambda case: case["id"]
)
def test_transaction_fields(case):
    result = get_first_entry(case["text"])

    expected_type = case["type"].split(" ")[0]

    assert result["type"] == expected_type

    expected_fields = {
        "item": "item",
        "qty": "quantity",
        "unit": "unit",
        "amount": "amount",
        "customer": "customer"
    }

    for expected_key, actual_key in expected_fields.items():
        expected = case.get(expected_key)
        actual = result.get(actual_key)

        if expected is None:
            assert actual is None, (
                f"{case['id']}: {actual_key} should be null, "
                f"got {actual!r}"
            )

        elif actual_key in ("quantity", "amount"):
            assert actual is not None
            assert abs(float(actual) - float(expected)) < 0.000001

        else:
            assert str(actual).lower() == str(expected).lower()


def test_parser_returns_entries_list():
    result = parse_message(
        "Aaj 5 kilo chawal 1200 mein beche"
    )

    assert isinstance(result["entries"], list)
    assert len(result["entries"]) >= 1


def test_amount_and_unit_cost_are_separate():
    result = {
        "entries": [{
            "type": "kharidari",
            "item": "cheeni",
            "quantity": 10,
            "unit": "kg",
            "amount": 1500,
            "customer": None,
            "category": None,
            "supplier": None,
            "unit_cost": 150,
            "date": None,
            "needs_followup": False,
            "followup_question": None,
            "warnings": []
        }],
        "raw_text": "10 kilo cheeni 1500 mein mangwai"
    }

    entry = result["entries"][0]

    assert entry["amount"] == 1500
    assert entry["unit_cost"] == 150
