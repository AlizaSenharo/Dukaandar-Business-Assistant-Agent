
# Dukaandar AI Parser — Test Report

## Test information

- Project: Dukaandar Business Assistant Agent
- Test data: `test_cases.json`
- Total test cases: 98
- Test runner: `test_parser.py`
- Parser module: `entry_parser.py`

## Baseline results

The original test-case data records the following baseline:

| Result | Count |
|---|---:|
| Pass | 30 |
| Fail | 68 |
| Total | 98 |
| Baseline pass rate | 30.61% |

These are the original recorded results, not the results of the updated parser.

## Updated parser results

| Result | Count |
|---|---:|
| Passed | Pending |
| Failed | Pending |
| Skipped | Pending |
| Executed | Pending |
| Pass rate | Pending |

## Test execution

Run the following command from the project root:

```bash
python -m pytest qa/test_parser.py -v
```

Or run the custom report:

```bash
python qa/test_parser.py
```

## Special integration tests

The following cases need additional backend/database validation:

- T096: repayment greater than outstanding customer balance.
- T097: sale quantity greater than available stock.

These cases are not fully validated by the standalone text parser.

## Final status

Pending execution of the updated parser against the complete test suite.

Do not mark the parser as fully passed until the test results have been reviewed and the failed cases have been fixed or documented.
