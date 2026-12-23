---
id: judge-cli
title: museum-judge, the verdict on the command line
status: implemented
owner: "@iladin"
approved_by: "@iladin"
interfaces: [museum-judge]
---

# museum-judge

## Problem

`museum/build.py` runs the compilers, in Python. It needs VERDICT's answer
without linking COBOL, and people need a way to ask by hand.

## Behaviour

`build/museum-judge` reads one trial on stdin, a fact per line, in any order:

| Line | Means |
|---|---|
| `C n` | the compiler's exit status, 0 to 255 (0 if left out) |
| `R n` | the program's exit status, 0 to 255 (0 if left out) |
| `T` | the program was stopped for running too long |
| `W\|text\|` | the next line it should print |
| `G\|text\|` | the next line it printed |

The text runs from the first bar to the last, so it may hold bars, and its
trailing spaces survive.

It writes one line: `RIGHT`, `WRONG line column`, `CRASHED`, `REFUSED`, `HUNG`
or `BAD-EXIT` (see `specs/implemented/verdict`), and exits 0.

Anything it can't use gives nothing on stdout, a message naming the input
line on stderr, and exit status 2: another kind of line, a status that isn't a
number from 0 to 255, text without its last bar or over 120 characters, more
than 20 lines of either kind, or no input at all.

## Compatibility

New interface, `experimental`.

## Non-goals

Running compilers, or judging more than one trial at a time.
