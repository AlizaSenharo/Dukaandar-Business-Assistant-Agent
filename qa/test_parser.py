
import json
import sys
from pathlib import Path
from typing import Any

# Project root ko Python path mein add karo.
ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from entry_parser import parse_message

TEST_CASES_FILE = Path(__file__).with_name("test_cases.json")

SKIP_EXTERNAL_VALIDATION = {
    "T096": "Customer ke existing udhaar balance ki database validation required hai.",
    "T097": "Available stock ki database validation required hai.",
}


def load_cases():
    with open(TEST_CASES_FILE, "r", encoding="utf-8") as file:
        data = json.load(file)

    if not isinstance(data, list):
        raise ValueError("test_cases.json must contain a JSON array.")

    return data


def get_entries(result: Any) -> list:
    """Parser ke supported output formats ko entries list mein convert karta hai."""
    if result is None:
        return []

    if isinstance(result, list):
        return result

    if isinstance(result, dict):
        entries = result.get("entries")

        if isinstance(entries, list):
            return entries

        # Single-entry dictionary support
        if "type" in result:
            return [result]

    return []


def normalize_type(value):
    if value is None:
        return None

    value = str(value).strip().lower()

    if value.startswith("2 entries:"):
        return "multiple"

    # Special expected labels ko base transaction type mein convert karo.
    return value.split(" ")[0].split("(")[0].strip()


def get_followup_flag(entry):
    return bool(
        entry.get("needs_followup")
        or entry.get("needs_follow_up")
    )


def compare_entry(case, entry):
    errors = []

    expected_type = normalize_type(case.get("type"))
    actual_type = normalize_type(entry.get("type"))

    if expected_type and expected_type != actual_type:
        errors.append(
            f"type expected={expected_type}, actual={actual_type}"
        )

    field_mapping = {
        "item": "item",
        "qty": "quantity",
        "unit": "unit",
        "amount": "amount",
        "customer": "customer",
    }

    for expected_key, actual_key in field_mapping.items():
        expected_value = case.get(expected_key)

        # Null expected values ko invent ya force nahi karna.
        if expected_value is None:
            continue

        actual_value = entry.get(actual_key)

        if isinstance(expected_value, (int, float)):
            try:
                if actual_value is None or abs(
                    float(actual_value) - float(expected_value)
                ) > 0.001:
                    errors.append(
                        f"{actual_key} expected={expected_value}, "
                        f"actual={actual_value}"
                    )
            except (TypeError, ValueError):
                errors.append(
                    f"{actual_key} expected={expected_value}, "
                    f"actual={actual_value}"
                )
        else:
            if str(actual_value).strip().lower() != str(
                expected_value
            ).strip().lower():
                errors.append(
                    f"{actual_key} expected={expected_value}, "
                    f"actual={actual_value}"
                )

    return errors


def run_tests():
    cases = load_cases()

    passed = 0
    failed = 0
    skipped = 0

    print("\nDUKAANDAR AI PARSER TEST REPORT")
    print("=" * 65)

    for case in cases:
        case_id = case.get("id", "UNKNOWN")
        text = case.get("text", "")
        
        if case_id in SKIP_EXTERNAL_VALIDATION:
            skipped += 1
            print(f"SKIP  {case_id}: {SKIP_EXTERNAL_VALIDATION[case_id]}")
            continue

        try:
            result = parse_message(text)
            entries = get_entries(result)

            expected_type = normalize_type(case.get("type"))
            errors = []

            if expected_type == "unknown":
                if entries:
                    actual_type = normalize_type(entries[0].get("type"))
                    if actual_type != "unknown":
                        errors.append(
                            f"Expected unknown input, got {actual_type}"
                        )
            elif expected_type == "multiple":
                expected_types = ["sale", "kharcha"]
                actual_types = [
                    normalize_type(entry.get("type"))
                    for entry in entries
                ]

                if actual_types != expected_types:
                    errors.append(
                        f"Expected entries={expected_types}, "
                        f"actual={actual_types}"
                    )
            else:
                if not entries:
                    errors.append("Parser returned no transaction entry.")
                else:
                    errors.extend(compare_entry(case, entries[0]))

            expected_followup = str(
                case.get("followup", "No")
            ).strip().lower().startswith("yes")

            if expected_followup and entries:
                if not any(get_followup_flag(entry) for entry in entries):
                    errors.append(
                        "Expected needs_followup=True, but it was not set."
                    )

            if errors:
                failed += 1
                print(f"FAIL  {case_id}: {' | '.join(errors)}")
            else:
                passed += 1
                print(f"PASS  {case_id}")

        except Exception as error:
            failed += 1
            print(f"ERROR {case_id}: {type(error).__name__}: {error}")

    total = len(cases)

    print("\n" + "=" * 65)
    print(f"Total cases : {total}")
    print(f"Passed      : {passed}")
    print(f"Failed      : {failed}")
    print(f"Skipped     : {skipped}")

    executed = passed + failed
    rate = (passed / executed * 100) if executed else 0

    print(f"Pass rate   : {rate:.2f}% (of executed tests)")
    print("=" * 65)

    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(run_tests())
