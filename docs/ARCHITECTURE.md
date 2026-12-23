# Architecture

The authoritative description is `project.yaml` (`architecture`), and
`make check-architecture` proves the code matches it on every PR. This page
explains it.

## Components

```mermaid
graph TD
    app["app<br/>src/app: JUDGE"] --> lib["lib<br/>src/lib: VERDICT"]
    app --> copybooks["copybooks<br/>src/copy: VERDREC"]
    lib --> copybooks
    tests["tests"] --> lib
    tests --> app
    tests --> copybooks
```

`docs/architecture.mmd` is the same graph generated from `project.yaml`
(`make docs`); the one above is written by hand for reading.

| Component | Path | Kind | Rule |
|---|---|---|---|
| copybooks | `src/copy` | record layouts | depend on nothing |
| lib | `src/lib` | subprograms | no I/O: no DISPLAY, ACCEPT, OPEN, READ, WRITE, STOP RUN |
| app | `src/app` | main programs | all I/O lives here |
| tests | `tests` | tests | may use anything |

## How dependencies are found

`tools/check_architecture.py` reads every COBOL source, strips comments and
literals, and records each `COPY name` (an edge to the component owning
`name.cpy`) and each `CALL "NAME"` (an edge to the component with that
`PROGRAM-ID`). An edge `project.yaml` doesn't declare, a constraint broken
(`lib` may not depend on `app`; copybooks depend on nothing; no cycles; no
`GO TO`), or a forbidden statement fails the check with the file and line.

## Data flow

```text
stdin (one trial: statuses, wanted lines, printed lines)
  --> JUDGE (app) --VERD-REC--> VERDICT (lib) --status, line, column-->
  --> JUDGE --> stdout (RIGHT, WRONG 1 8, CRASHED, REFUSED, HUNG, BAD-EXIT)
```

`VERD-REC` (`src/copy/VERDREC.cpy`) is the only interface between them. VERDICT
keeps no state.

The museum sits outside the COBOL components:

```text
exhibits/*/ --> museum/build.py --> measure.py --> cobc, gcobol-15, gcobol-16,
                     |                  |          cobol2rust, ferrobol, ourobol
                     |                  +--> build/museum-judge (the verdicts)
                     +--> build/museum.json --> render.py, beetle.py --> build/site
```

It is Python because it runs other programs and writes HTML. What a run means
is decided by the COBOL above, and `render.py` reads nothing but the
measurements, so a page can't claim something that wasn't measured.

## Why this shape

See `docs/DESIGN_DECISIONS.md`. In short: pure subprograms behind copybook
records can be unit tested (cutlass), property tested, mutation tested and
called from any program; I/O at the edge keeps it that way.

## Changing the architecture

A new component or dependency is a design decision: write a spec
(`.agents/skills/spec-writing`), get it approved, then change `project.yaml`
and the code in the same PR. `project.yaml` is a protected path.
