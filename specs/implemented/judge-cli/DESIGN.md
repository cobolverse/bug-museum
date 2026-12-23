# Design: judge-cli

## Components

`app` (JUDGE.cbl), which calls `lib`.

## Interfaces

Lines of text, so a trial can be typed, saved and read in a diff.

## Alternatives considered

- **JSON:** COBOL would need a parser, and a person couldn't type it.
- **Text without the closing bar:** LINE SEQUENTIAL input drops trailing
  spaces, and trailing spaces are what some of these bugs are about.

## Risks

GnuCOBOL refuses control characters in LINE SEQUENTIAL records.
`museum/measure.py` replaces unprintable characters before asking.
