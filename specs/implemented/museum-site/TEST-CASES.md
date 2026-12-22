# Test cases: museum-site

All in `tests/museum/test_museum.py`.

| ID | Case | Expected |
|---|---|---|
| TC-MUS-001 | Every exhibit in the repository | loads, has evidence for each culprit, and none of it says RIGHT |
| TC-MUS-002 | Labels with an unknown wing, an unknown culprit, no expected output, a gap in the numbers | refused, naming the exhibit |
| TC-MUS-003 | Every exhibit through GnuCOBOL | prints `expected.txt`, unless GnuCOBOL is a culprit |
| TC-MUS-004 | Programs that print the wrong thing, crash, never end, or don't compile | WRONG, CRASHED, HUNG, REFUSED |
| TC-MUS-005 | Output that is unprintable, too wide or too long | cut and replaced so the judge accepts it |
| TC-MUS-006 | Culprits right, wrong, missing; a false alarm | extinct, alive, unchecked, innocent |
| TC-MUS-007 | Evidence that says RIGHT, or GnuCOBOL disagreeing | a problem; a fixed bug is not one |
| TC-MUS-008 | `--record` on a real bug, and on a program the compiler gets right | writes caught.json; refuses |
| TC-MUS-009 | The rendered site | a page per exhibit, every local link and file exists, COBOL text is escaped |
| TC-MUS-010 | Output that differs in a character, past the end of a line, and by a line | the right character is marked |
| TC-MUS-011 | ferrobol, which compiles and runs in one step | a refusal and a crash are told apart |
| TC-MUS-012 | Beetles | the same twice, different per damage, well-formed SVG |
| TC-MUS-013 | `--strict` with a compiler missing | fails; without it, a warning |
