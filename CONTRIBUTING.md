# Contributing

Humans and agents follow the same process and pass the same checks.

1. **Open an issue or a spec first** for anything that changes behaviour.
   Specs live in `specs/proposed/` (`specs/README.md`); a maintainer approves
   them. Bug fixes that restore specified behaviour can go straight to a PR.
2. **Set up**: open the devcontainer, or `make setup` (`docs/DEVELOPMENT.md`).
3. **Branch** from `main`. Commits and the PR title follow
   [Conventional Commits](https://www.conventionalcommits.org):
   `fix(lib): ...`, `feat(app): ...`, `test: ...`, `docs: ...`.
4. **Test first.** Every test names the spec case it proves; every bug fix adds
   a test that failed before it (`docs/TESTING.md`).
5. **`make validate`** before you push. If you changed `src/lib/` or tests,
   `make mutation` too.
6. **Update** `CHANGELOG.md` (Unreleased), the spec's `IMPLEMENTATION.md`, and
   any doc your change made wrong.
7. **Open a PR** with the template. Agents add their run report
   (`make report`, `docs/OBSERVABILITY.md`).
8. **Review**: CI must be green, and someone other than the author reviews it.
   Changes to protected paths (`project.yaml: protected_paths`) need a
   maintainer's `approved: protected-paths` label.

## What belongs in the museum

One bug, one exhibit, and only if there is something to say about it.

- **The program** is the smallest that still shows the bug.
  [cobreduce](https://github.com/cobolverse/cobreduce) can cut it down.
- **The expected output** comes from the standard. GnuCOBOL should print it
  too, unless the bug is GnuCOBOL's.
- **The culprits** are the compilers that got it wrong, each with the commit
  it was caught at (`null` for GnuCOBOL and gcobol, whose version is recorded).
- **The evidence** is `caught.json`. Write it with
  `museum/build.py --record <id>`, never by hand. For an old commit, first run
  `scripts/get-compilers.sh ferrobol@<commit>`.
- **The story** says what the program expects, what it got, how the bug was
  found, and what it shows. Plain words, two to four short paragraphs. Say when
  a cause is a guess. Be kind: these are other people's compilers, and ours.
- **The links** go to a public report, fix or repro. Report a bug to its
  owners before or when you donate it.

By contributing you agree that your contribution is licensed under the
project's license (MIT).

AI-assisted contributions are welcome under the same rules. Say which agent
and model in the run report; you are responsible for what you submit.
