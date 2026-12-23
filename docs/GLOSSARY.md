# Glossary

**88-level (condition name).** A named value of a data item:
`88 VERD-RIGHT VALUE "00"` lets code say `IF VERD-RIGHT` and
`SET VERD-RIGHT TO TRUE`.

**Agent run report.** A JSON record of what an agent did in one task
(`agent-runs/`, `docs/OBSERVABILITY.md`).

**Alive, extinct.** An exhibit is alive while one of its culprits still gets the
program wrong, and extinct once none does.

**cobc.** The GnuCOBOL compiler. It translates COBOL to C and calls a C compiler.

**cobcov.** cobolverse's COBOL coverage tool.

**Component.** A directory of code with declared dependencies, in
`project.yaml: architecture.components`.

**Copybook.** A file of COBOL source pulled in with `COPY NAME.`; here, the
record layouts that programs share (`src/copy/*.cpy`).

**Culprit.** A compiler that had the bug, with the commit it was caught at
(`exhibits/*/exhibit.yaml`).

**CARS.** The cobolverse AI Repository Standard (`STANDARD.md`).

**cutlass.** cobolverse's COBOL unit test framework (`third_party/cutlass`).

**Equivalent mutant.** A code change no input can detect (`x > 9` vs `x >= 9`
when `x` is always even); not counted in the mutation score.

**Eval.** A task with an objective grade, for measuring agents on this repo
(`evals/`, `docs/AGENT-EVALS.md`).

**Exhibit.** One bug: a directory in `exhibits/`.

**Fixed format.** Classic COBOL layout: columns 1-6 sequence numbers, 7 an
indicator (`*` comment, `-` continuation), 8-72 code, 73+ ignored.

**Golden test.** Compares a program's whole output with a saved file.

**LINKAGE SECTION.** The data a subprogram receives from its caller
(`PROCEDURE DIVISION USING ...`).

**Mutation score.** Killed mutants / (killed + survived).

**Paragraph.** A named block of COBOL statements, run with `PERFORM`.

**PIC (PICTURE).** A field's type and size: `PIC 9(4)` is four decimal digits,
`PIC X(32)` 32 characters. Values that don't fit are truncated silently.

**Property test.** Checks an invariant over many random inputs.

**Protected path.** A path agents may not change without a person's approval
(`project.yaml: protected_paths`).

**Reference modification.** A substring: `VERD-GOT-TEXT(5:1)` is the 5th
character (1-based).

**Repro.** The smallest program that still shows a bug.

**Spec / test case ID.** A spec in `specs/` lists cases like `TC-VER-007`;
the test proving a case names it.

**Subprogram.** A COBOL program run with `CALL`, ending in `GOBACK`.

**Trial.** One program through one compiler, and what came of it: the input of
`museum-judge`.

**Verdict.** What a trial amounts to: right, wrong, crashed, refused, hung or a
bad exit status. Decided by `src/lib/VERDICT.cbl`.

**Wing.** A room of the museum: a compiler's own bugs, shared ones, or false
alarms.
