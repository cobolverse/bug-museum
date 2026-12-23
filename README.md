# bug-museum

**A museum of COBOL compiler bugs.** Each one is pinned with the smallest
program that shows it, the story of how it was found, and what every open
COBOL compiler makes of it today.

**[cobolverse.github.io/bug-museum](https://cobolverse.github.io/bug-museum/)**

[![CI](https://github.com/cobolverse/bug-museum/actions/workflows/ci.yml/badge.svg)](https://github.com/cobolverse/bug-museum/actions/workflows/ci.yml)
[![Pages](https://github.com/cobolverse/bug-museum/actions/workflows/pages.yml/badge.svg)](https://github.com/cobolverse/bug-museum/actions/workflows/pages.yml)

![The Compiler Bug Museum: three beetles in frames, one with a broken wing](site/preview.png)

Most of the bugs were found by programs that write random COBOL
([crustsmith](https://github.com/cobolverse/crustsmith),
[cobsmith](https://github.com/cobolverse/cobsmith)) and run it through several
compilers to see who disagrees. The compilers are
[GnuCOBOL](https://gnucobol.sourceforge.io/),
[gcobol](https://gcc.gnu.org/onlinedocs/gcobol/) (in GCC),
[cobol2rust](https://github.com/cobolverse/cobol2rust),
[ferrobol](https://github.com/cobolverse/ferrobol) and
[ourobol](https://github.com/cobolverse/ourobol).

## Nobody types "fixed"

Whenever the site is built, every program goes through every compiler. A bug
is **alive** while a compiler that had it still gets it wrong, and **extinct**
once they all get it right. The published site is rebuilt every Monday with the
newest compilers, so a bug dies on the page soon after its fix is merged.

The verdict comes from `museum-judge`, a COBOL program. It takes what a program
should print and what it did, and says who is right:

```console
$ printf 'C 0\nR 0\nW|K=+00005|\nG|K=+00000|\n' | build/museum-judge
WRONG 1 8
```

Line 1, column 8. The page marks that character.

## Look around

```sh
make setup                           # check the toolchain
scripts/get-compilers.sh             # cobol2rust, ferrobol and ourobol, into deps/
make site                            # run every exhibit, write build/site
python3 -m http.server -d build/site # open http://localhost:8000
make try EX="past-the-end is-not"    # just the verdicts, in the terminal
```

A compiler that isn't installed is left out.

## Donate a bug

Make a directory in `exhibits/` with `exhibit.yaml`, `repro.cbl` and
`expected.txt` (copy the nearest one), run
`museum/build.py --record <id>` to collect the evidence, and open a pull
request. What belongs in the museum, and what goes in the story, is in
[CONTRIBUTING.md](CONTRIBUTING.md).

## Layout

```text
exhibits/<id>/               one bug: label and story, program, expected output, evidence
museum/                      build.py (the command), measure.py, render.py, beetle.py
site/                        style, script and fonts
src/{copy,lib,app}/          VERDICT and museum-judge (COBOL)
tests/{unit,property,golden,museum,mutation}/
specs/  docs/  evals/  agent-runs/
tools/  scripts/  Makefile   the checks, and the commands that run them (make help)
```

The repository was made from
[cob_template](https://github.com/cobolverse/cob_template) and keeps its
checks: `make validate` runs what CI runs. Agents start at `AGENTS.md`.

## License

[MIT](LICENSE). The fonts in `site/fonts/` are under the SIL Open Font License.
