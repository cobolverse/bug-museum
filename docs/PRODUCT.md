# Product

## What bug-museum is for

A museum of COBOL compiler bugs on GitHub Pages. Each exhibit has the smallest
program that shows the bug, the story of how it was found, and what six
compilers make of the program today. The compilers run when the site is built,
so an exhibit is marked extinct because its bug is gone, not because somebody
remembered to say so.

Who it's for: people who like a good bug; people writing compilers, who can
check theirs against 38 small programs that broke somebody else's; and anyone
wondering what fuzzing a compiler finds.

## How the repository is run

bug-museum was made from `cobolverse/cob_template`, and keeps its three goals:

1. **Easy for an agent to understand.** Facts live in `project.yaml` and are
   checked against the code, so they can't drift. `AGENTS.md` is the
   onboarding; skills are the procedures.
2. **Hard for an agent to break.** Architecture rules, protected paths,
   warnings-as-errors, pinned actions and the ruleset on `main` are enforced
   by tools, not by asking nicely.
3. **Straightforward to prove a change correct.** One command (`make validate`)
   runs what CI runs. Tests trace to spec cases, mutation testing shows the
   tests would catch wrong code, and every agent writes a run report.

## Out of scope

A bug tracker (each compiler has one, and exhibits link to it), every bug ever
found (`CONTRIBUTING.md` says which belong), and running the compilers in the
browser ([cobolt](https://github.com/cobolverse/cobolt) does some of that).
