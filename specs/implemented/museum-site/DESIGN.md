# Design: museum-site

## Components

`exhibits/` (data), `museum/measure.py` (runs compilers), `museum/render.py`
and `museum/beetle.py` (pages and drawings), `museum/build.py` (the command),
`site/` (style, script, fonts). Python drives other programs and writes HTML;
the verdict is COBOL.

## Interfaces

`build/museum.json`, then published as `data/museum.json`. `render.py` reads
nothing else, so a page can't say something that wasn't measured.

## Alternatives considered

- **Building the old, buggy compilers in CI:** seven builds on every push to
  learn what a fixed commit did last time. `--record` does it once and the
  evidence is committed; anyone can record it again.
- **A `fixed: true` flag:** someone has to remember to set it, and someone
  else has to believe it.
- **Pinned compilers on the published site:** then nothing ever goes extinct.
  Pull requests use pins; `main` and a weekly run use the newest versions.

## Risks

- A new version of a compiler doesn't build: the Pages run fails and the last
  site stays up.
- Undefined behaviour looks different on another machine: `past-the-end`
  prints whatever is stored next. Its story says so, and only the verdict,
  not the text, decides anything.
