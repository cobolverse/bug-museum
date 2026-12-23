# Design: verdict

## Components

`copybooks` (VERDREC.cpy) and `lib` (VERDICT.cbl). No I/O.

## Interfaces

One record in and out. Text is a length and 120 characters, because a COBOL
field can't otherwise say how many trailing spaces were printed.

## Alternatives considered

- **Comparing in museum/build.py:** one line of Python, except for the
  position of the first difference. The museum is about COBOL compilers, and
  its judge should be a program they compile.
- **Longer output:** the repros are the smallest that show a bug. None prints
  more than two lines, so 20 leaves room.

## Risks

GnuCOBOL compiles the judge and is also judged. The unit, property and
mutation tests are what make its verdicts trustworthy, not the compiler.
