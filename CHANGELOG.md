# Changelog

All notable changes to this project are documented here. The format is
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and versions follow
[Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.1.0] - 2026-12-28

### Added

- Created from cobolverse/cob_template.
- 38 exhibits (`exhibits/`), each with its program, story and evidence.
- `VERDICT` (`src/lib/`, `src/copy/VERDREC.cpy`): right, wrong and where,
  crashed, refused or hung. `museum-judge` (`src/app/`) is its command line.
- `museum/`: runs every exhibit through six compilers and writes the site.
  `make site`, `make try`, `scripts/get-compilers.sh`.
- The Pages workflow, which rebuilds the site every Monday with the newest
  compilers.
- Agent evals about this repository's own code.
