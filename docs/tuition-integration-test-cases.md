# Tuition integration test cases

These cases exercise `TuitionCalculator` and `InstallmentCalculator` together using their real implementations. They do not invoke HTTP, controllers, or a database.

## Traceability

The repository contains `docs/Ly_Tuition_Test_Cases.docx`, but no text SRS or machine-readable SRS clause IDs. The requirement descriptions below map the tuition scenarios specified for this task; `REQ-*` labels are local traceability labels, not IDs claimed to exist in the SRS. Confirm exact clause wording and any required remainder order against the source DOCX before treating this mapping as a formal SRS citation.

| Requirement / scenario | Test case | Assertions |
| --- | --- | --- |
| `REQ-TUITION-BASE`: 4 credits at 450,000 per credit, with no balance, may be paid in 1 installment. | `4 credits with no balance in one installment` | Base 1,800,000; balance 0; total 1,800,000; installments `[1800000]`; installment sum equals total. |
| `REQ-TUITION-BALANCE`: deduct a 100,000 balance from the 4-credit base and split the resulting 1,700,000 into 3 installments, including a non-even split. | `4 credits with 100000 balance split three ways` | Base, applied balance, total, installment values, and installment sum. |
| `REQ-TUITION-CAP`: a balance greater than the base must not produce negative tuition. | `balance above the tuition base` | Total is 0; three installments are 0; sum equals total. |
| `REQ-TUITION-EXACT-BALANCE`: the 150,000 balance is fully applied rather than rounded. | `150000 balance is applied without rounding` | Total is 1,650,000; three installments are 550,000; sum equals total. |
| `REQ-INSTALLMENT-RANGE`: the number of installments must be from 1 through 12. | Invalid installment-count data provider | `InvalidArgumentException` for 0, -1, and 13 after calculating tuition. |

The non-even expected vector currently assumes the remainder is assigned to the earliest installments. The total-conservation assertion is independent and checks the required sum for every valid case.

## Execution evidence

Run the relevant existing calculator unit tests together with the new integration test from the repository root:

```powershell
php artisan test tests/Regression/TuitionInstallmentIntegrationTest.php tests/Unit/TuitionCalculatorTest.php tests/Unit/InstallmentCalculatorTest.php --no-ansi
```

The captured output in `docs/tuition-integration-test-output.txt` records 10 passing tests (15 assertions). No application code is changed to make these tests pass.

The full suite was also attempted. It stops during test discovery with `Cannot declare class Tests\Unit\CreditLoadPolicyTest, because the name is already in use` from the existing `tests/Regression/CreditLoadPolicyTest.php`; its output is in `docs/tuition-full-suite-output.txt`. This is outside the tuition integration change and was not modified.

## Discrepancy record

No expected/actual discrepancy was observed in the relevant calculator tests. The full-suite test-discovery failure is recorded above and in its output log; it is unrelated to a tuition assertion. If a future assertion fails, record the input, expected value, actual value, suspected cause, and matching log excerpt here; do not modify the calculators to force a pass.
