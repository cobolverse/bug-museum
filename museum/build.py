#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Open the museum: run every exhibit, then write the site.

  museum/build.py                  run every compiler found, write build/site
  museum/build.py --strict         fail if a compiler is missing or the
                                   evidence doesn't hold up (CI does this)
  museum/build.py --only ID ...    print the verdicts for some exhibits
  museum/build.py --record ID ...  catch a bug: write exhibits/ID/caught.json
                                   from the versions named in exhibit.yaml
  museum/build.py --render         only redraw, from the last measurements

GnuCOBOL and gcobol come from the PATH. cobol2rust, ferrobol and ourobol
are checkouts in deps/ (scripts/get-compilers.sh fetches and builds them);
the old versions that --record needs are deps/<compiler>-<commit>.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
from pathlib import Path

import measure
import render
from measure import COMPILERS, ROOT, ExhibitError

SITE = ROOT / "site"
CHECKOUTS = {"cobol2rust": measure.Cobol2Rust, "ferrobol": measure.Ferrobol,
             "ourobol": measure.Ourobol}


def caught_file(ex) -> Path:
    return ex.folder / "caught.json"


def caught(ex) -> dict:
    """The recorded evidence against each culprit."""
    try:
        return json.loads(caught_file(ex).read_text())
    except (OSError, ValueError) as e:
        raise ExhibitError(f"{ex.id}: no evidence ({e}); run "
                           f"museum/build.py --record {ex.id}") from e


def record(ex, today: dict, deps: Path) -> dict:
    """Run the culprits at the versions they were caught at."""
    evidence = {}
    for cid, commit in ex.culprits.items():
        compiler = CHECKOUTS[cid](deps / f"{cid}-{commit}") if commit \
            else today[cid]
        version = compiler.version()
        if not version or (commit and not commit.startswith(version[:7])):
            raise ExhibitError(f"{ex.id}: {cid} {commit or ''} isn't "
                               "installed, so there is nothing to record")
        trial = measure.attempt(ex, compiler).as_dict()
        if trial["verdict"] == "RIGHT":
            raise ExhibitError(f"{ex.id}: {cid} {version} gets it right; "
                               "that's no bug")
        evidence[cid] = {"version": version, **trial}
    caught_file(ex).write_text(json.dumps(evidence, indent=2) + "\n")
    return evidence


def status(ex, today: dict) -> str:
    """alive, extinct, innocent or unchecked, from today's verdicts."""
    if ex.wing == "false-alarms":
        return "innocent"
    seen = [today[c]["verdict"] for c in ex.culprits if c in today]
    if any(v != "RIGHT" for v in seen):
        return "alive"
    return "extinct" if len(seen) == len(ex.culprits) else "unchecked"


def problems(ex, evidence: dict, today: dict) -> list[str]:
    """What is wrong with an exhibit as evidence."""
    found = []
    if set(evidence) != set(ex.culprits):
        found.append(f"{ex.id}: caught.json and culprits disagree")
    for cid, trial in evidence.items():
        if trial["verdict"] == "RIGHT":
            found.append(f"{ex.id}: caught.json says {cid} was right")
    reference = today.get("gnucobol")
    if reference and "gnucobol" not in ex.culprits \
            and reference["verdict"] != "RIGHT":
        found.append(f"{ex.id}: GnuCOBOL disagrees with expected.txt "
                     f"({reference['verdict']})")
    return found


def survey(exhibits: list, compilers: list) -> tuple[dict, list[str]]:
    """Run everything; (the page's data, problems)."""
    present = [(c, c.version()) for c in compilers]
    present = [(c, v) for c, v in present if v]
    jobs = [(ex, c) for ex in exhibits for c, _ in present]
    trials = iter(measure.attempt_all(jobs))
    versions = {c.id: v for c, v in present}
    data = {
        "measured": dt.datetime.now(dt.timezone.utc).date().isoformat(),
        "compilers": {cid: {"name": name, "version": versions.get(cid, "")}
                      for cid, name in COMPILERS.items()},
        "exhibits": [],
    }
    complaints = []
    for ex in exhibits:
        today = {c.id: next(trials).as_dict() for c, _ in present}
        evidence = caught(ex)
        complaints += problems(ex, evidence, today)
        data["exhibits"].append({
            "id": ex.id, "number": ex.number, "title": ex.title,
            "species": ex.species, "wing": ex.wing,
            "status": status(ex, today),
            "damage": evidence[next(iter(ex.culprits))]["verdict"],
            "found": ex.found, "found_by": ex.found_by,
            "culprits": list(ex.culprits), "flags": ex.flags,
            "source": ex.source,
            "copybooks": {p.name: p.read_text() for p in ex.copybooks},
            "expected": measure.lines_of(ex.expected),
            "caught": {c: evidence[c] for c in ex.culprits},
            "today": today, "story": ex.story, "links": ex.links,
        })
    return data, complaints


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", type=Path, default=ROOT / "build/site")
    ap.add_argument("--deps", type=Path, default=ROOT / "deps")
    ap.add_argument("--strict", action="store_true")
    ap.add_argument("--render", action="store_true")
    ap.add_argument("--only", nargs="+", metavar="ID")
    ap.add_argument("--record", nargs="+", metavar="ID")
    args = ap.parse_args(argv)
    # Kept outside --out, which render() empties.
    saved = ROOT / "build/museum.json"

    if args.render:
        render.render(json.loads(saved.read_text()), args.out, SITE)
        print(f"museum: redrew {args.out}")
        return 0
    try:
        exhibits = measure.load_all()
        compilers = measure.todays(args.deps)
        chosen = args.only or args.record
        if chosen and chosen != ["all"]:
            unknown = set(chosen) - {e.id for e in exhibits}
            if unknown:
                raise ExhibitError("no such exhibit: "
                                   + ", ".join(sorted(unknown)))
            exhibits = [e for e in exhibits if e.id in chosen]
        if args.record:
            today = {c.id: c for c in compilers}
            for ex in exhibits:
                for cid, t in record(ex, today, args.deps).items():
                    print(f"{ex.id}: {cid} {t['version']} {t['verdict']}")
            return 0
        data, complaints = survey(exhibits, compilers)
    except ExhibitError as e:
        print(f"museum: {e}", file=sys.stderr)
        return 2

    missing = [c["name"] for c in data["compilers"].values()
               if not c["version"]]
    if args.only:
        for ex in data["exhibits"]:
            print(f"{ex['id']}: {ex['status']}")
            for cid, t in ex["today"].items():
                print(f"  {'*' if cid in ex['culprits'] else ' '} {cid:<11}"
                      f"{t['verdict']:<9}{' / '.join(t['output'])}")
    else:
        saved.parent.mkdir(exist_ok=True)
        saved.write_text(json.dumps(data, indent=1) + "\n")
        render.render(data, args.out, SITE)
        tally = {}
        for ex in data["exhibits"]:
            tally[ex["status"]] = tally.get(ex["status"], 0) + 1
        print(f"museum: {len(data['exhibits'])} exhibits in {args.out} ("
              + ", ".join(f"{n} {s}" for s, n in sorted(tally.items())) + ")")
    for name in missing:
        print(f"museum: {name} not found, so not run", file=sys.stderr)
    for c in complaints:
        print(f"museum: {c}", file=sys.stderr)
    return 1 if args.strict and (missing or complaints) else 0


if __name__ == "__main__":
    sys.exit(main())
