---
id: verdict
title: Did this compiler get this program right?
status: implemented
owner: "@iladin"
approved_by: "@iladin"
interfaces: [VERDICT]
---

# Verdict

## Problem

The museum says of every bug and every compiler: right, wrong, crashed or
refused. That judgement has to be the same for all of them, exact, and made
by one small piece of code that can be tested on its own.

## Behaviour

`CALL "VERDICT" USING VERD-REC` (`src/copy/VERDREC.cpy`) with the compiler's
exit status, the program's exit status (128 + N for death by signal N),
whether it was stopped for running too long, the lines it should print and
the lines it printed. The first of these that applies is the verdict:

| `VERD-STATUS` | 88-level | When |
|---|---|---|
| `90` | `VERD-BAD-INPUT` | more than 20 lines on either side, or a line over 120 characters |
| `03` | `VERD-REFUSED` | the compiler's status is not 0 |
| `04` | `VERD-HUNG` | it was stopped for running too long |
| `02` | `VERD-CRASHED` | the program's status is over 128 |
| `01` | `VERD-WRONG` | the output differs |
| `05` | `VERD-BAD-EXIT` | the output is right and the status is 1 to 128 |
| `00` | `VERD-RIGHT` | none of the above |

Output is compared exactly. Trailing spaces count, unlike in COBOL's own
comparison. For `VERD-WRONG`, `VERD-LINE` and `VERD-COLUMN` (from 1) say where
the two first differ: the first differing character, one past the end of the
shorter line, or column 1 of a line only one side has. Otherwise both are 0.
Every output is set on every call.

## Compatibility

New interface, `experimental`.

## Non-goals

Judging how bad a wrong answer is. Reading files or running anything.
