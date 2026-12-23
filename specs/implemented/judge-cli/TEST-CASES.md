# Test cases: judge-cli

| ID | Case | Expected | Test |
|---|---|---|---|
| TC-JUD-001 | Two equal lines | `RIGHT` | tests/golden/right |
| TC-JUD-002 | A difference on line 2 | `WRONG 2 4` | tests/golden/wrong |
| TC-JUD-003 | Only trailing spaces differ | WRONG after the text | tests/golden/trailing_space |
| TC-JUD-004 | A difference in column 120 | `WRONG 1 120` | tests/golden/column_120 |
| TC-JUD-005 | Each other verdict | `CRASHED`, `REFUSED`, `HUNG`, `BAD-EXIT` | tests/golden/crashed, refused, hung, bad_exit |
| TC-JUD-006 | 121 characters; 21 `W` lines; 21 `G` lines | exit 2, no output | tests/golden/too_long, too_many_wanted, too_many_got |
| TC-JUD-007 | An unknown line, no closing bar, a status that is no number or too big | exit 2, no output | tests/golden/unknown_fact, no_bar, bad_status, big_status |
| TC-JUD-008 | No input | exit 2, no output | tests/golden/empty |
