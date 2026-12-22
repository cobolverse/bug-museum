# Test cases: verdict

| ID | Case | Expected | Test |
|---|---|---|---|
| TC-VER-001 | Same output, status 0; nothing wanted and nothing printed | RIGHT, 0, 0 | tests/unit/VERDICT.cut |
| TC-VER-002 | A character differs, on line 2, then also on line 1 | WRONG at the first | tests/unit/VERDICT.cut |
| TC-VER-003 | Three trailing spaces too many; two characters short | WRONG one past the shorter line | tests/unit/VERDICT.cut |
| TC-VER-004 | A line missing; a line extra | WRONG, column 1 of that line | tests/unit/VERDICT.cut |
| TC-VER-005 | Status over 128, output right or wrong; status 128 | CRASHED; 128 is not a crash | tests/unit/VERDICT.cut |
| TC-VER-006 | Compiler status 1, whatever else | REFUSED | tests/unit/VERDICT.cut |
| TC-VER-007 | Stopped for running too long | HUNG | tests/unit/VERDICT.cut |
| TC-VER-008 | Right output with status 1; wrong output with status 1 | BAD-EXIT; WRONG | tests/unit/VERDICT.cut |
| TC-VER-009 | 21 lines, or 121 characters, on either side | BAD-INPUT | tests/unit/VERDICT.cut |
| TC-VER-010 | 20 lines of 120 characters | judged | tests/unit/VERDICT.cut |
| TC-VER-011 | A right trial after a wrong one | RIGHT, 0, 0 | tests/unit/VERDICT.cut |

## Properties

`tests/property/VERDPROP.cbl`, 5,000 random cases a run:

| ID | Property |
|---|---|
| TC-VER-P1 | Output equal to itself is RIGHT. |
| TC-VER-P2 | Change one character and the verdict is WRONG at that line and column, whichever side changed. |
| TC-VER-P3 | Cut a line short and the verdict is WRONG one past its new end. |
| TC-VER-P4 | A refusal, a timeout and a crash don't depend on the output. |
