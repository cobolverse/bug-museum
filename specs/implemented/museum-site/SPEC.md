---
id: museum-site
title: The exhibits, how they are measured, and the site
status: implemented
owner: "@iladin"
approved_by: "@iladin"
interfaces: []
---

# The museum

## Problem

The compilers in and around cobolverse are fuzzed every night, and the bugs
end up in issues, READMEs and commit messages. Each has a small program and
usually a good story, and nobody will ever read them there. A page that
collects them also has to stay true: bugs get fixed, and a list typed by hand
doesn't notice.

## Behaviour

### An exhibit

A directory `exhibits/<id>/`:

| File | Holds |
|---|---|
| `exhibit.yaml` | the label: number, title, mock-Latin species, wing, date found, who found it, culprits, story, links |
| `repro.cbl` | the smallest program that shows the bug |
| `expected.txt` | what it should print, byte for byte |
| `*.cpy` | copybooks, if it needs them |
| `caught.json` | the evidence: what each culprit did, recorded by `--record` |

`culprits` maps a compiler to the commit it was caught at, or to `null` for a
packaged compiler (GnuCOBOL, gcobol), whose version is recorded instead. Numbers
run from 1 without gaps. A label naming a wing or compiler the museum doesn't
have, without a story, a link or an expected output, is an error.

### Measuring

`museum/build.py` runs every exhibit through GnuCOBOL, gcobol 15, gcobol 16,
cobol2rust, ferrobol and ourobol, each in an empty directory, and asks
`museum-judge` for the verdict. It then says of each exhibit:

- **alive**: at least one culprit still doesn't get it right;
- **extinct**: every culprit gets it right;
- **innocent** (shown as "Not a bug"): it is in the `false-alarms` wing;
- **unchecked**: a culprit wasn't installed, and the others get it right.

With `--strict`, a missing compiler is a failure. So is evidence that doesn't
hold up: a culprit recorded as RIGHT, or GnuCOBOL disagreeing with
`expected.txt` when it isn't a culprit. A bug being fixed is never a failure.

### The site

A front page with a room per wing and a beetle per exhibit, filters by state
and by kind of bug, and a page per exhibit: what it printed against what it
should print with the first difference marked, the story, the program, and
every compiler's answer then and now. `data/museum.json` holds everything the
pages show. The pages work without JavaScript, except the filters.

A beetle is drawn from its exhibit and is always the same: colour is the wing,
size the length of the program, and the damage the verdict (one mark out of
place for WRONG, a broken wing for CRASHED, folded legs for REFUSED, only an
outline for a false alarm).

## Compatibility

New.

## Non-goals

Running the big compilers in the browser. Listing every bug ever found: one
bug, one pin, and only if there is something to say about it. Reporting bugs
upstream.
