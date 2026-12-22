# Implementation: museum-site

- **Code:** `museum/`, `site/`, `exhibits/`, `scripts/get-compilers.sh`,
  `.github/workflows/pages.yml`.
- **Tests:** `tests/museum/test_museum.py`. They need GnuCOBOL; the other
  compilers are faked. The Pages workflow runs the real ones, `--strict`.
- **Deviations from the spec:** none.
- **Follow-ups:** exhibits for bugs the nightly run files from now on.
