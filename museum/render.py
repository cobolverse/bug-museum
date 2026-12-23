# SPDX-License-Identifier: MIT
"""Turn the museum's measurements into pages.

render() writes the whole static site: the front page with every room, and
one page per exhibit. It gets the dictionary museum/build.py also publishes
as data/museum.json, so a page can't claim anything that wasn't measured.
"""

from __future__ import annotations

import base64
import html
import json
import re
import shutil
from datetime import date
from pathlib import Path

from beetle import beetle

URL = "https://cobolverse.github.io/bug-museum/"
REPO = "https://github.com/cobolverse/bug-museum"
COBOLT = "https://cobolverse.github.io/cobolt/"
NAME = "The Compiler Bug Museum"
ROOMS = {
    "gcobol": ("The gcobol room", "gcobol is the COBOL compiler inside GCC. "
               "It is new, it is large, and random programs find its corners "
               "quickly."),
    "gnucobol": ("The GnuCOBOL room", "The museum's reference, more than "
                 "twenty years old. It settles most arguments about what "
                 "COBOL should do. These are the times it was the one "
                 "mistaken."),
    "cobol2rust": ("The cobol2rust room", "cobol2rust turns COBOL into Rust. "
                   "The languages disagree about strings, zeros and decimal "
                   "places, and the disagreements end up here."),
    "shared": ("Found in two places", "Bugs that two compilers had at the "
               "same time."),
    "ferrobol": ("The ferrobol room", "ferrobol is a small COBOL compiler "
                 "written in Rust, with its own virtual machine."),
    "ourobol": ("The ourobol room", "ourobol is a COBOL compiler written in "
                "COBOL. It compiles itself, and it writes C."),
    "false-alarms": ("Not bugs after all", "Reported, investigated and "
                     "found innocent. They are drawn in outline."),
}
KINDS = {"WRONG": "Wrong answer", "CRASHED": "Crash", "REFUSED": "Refused",
         "HUNG": "Never finished", "BAD-EXIT": "Wrong exit status"}
STATUS = {"alive": "Still alive", "extinct": "Extinct",
          "innocent": "Not a bug", "unchecked": "Not checked"}
SIGNALS = {132: "illegal instruction", 134: "aborted",
           136: "arithmetic fault", 139: "segmentation fault"}


def esc(text) -> str:
    return html.escape(str(text), quote=True)


def curly(text: str) -> str:
    text = re.sub(r'(^|[\s(])"', "\\1\u201c", text)
    return text.replace('"', "\u201d").replace("'", "\u2019")


def prose(text: str) -> str:
    """`backticks` become code; quotes outside them become curly."""
    parts = str(text).split("`")
    return "".join(f"<code>{esc(p)}</code>" if i % 2 else esc(curly(p))
                   for i, p in enumerate(parts))


def day(iso: str) -> str:
    d = date.fromisoformat(iso)
    return f"{d.day} {d:%B %Y}"


def plural(n: int, one: str, many: str) -> str:
    return f"{n} {one if n == 1 else many}"


def screen(lines: list, at=None) -> str:
    """Program output, with the character at (line, column) marked."""
    out = []
    for i, text in enumerate(lines, 1):
        if at and i == at[0]:
            c = at[1] - 1
            text = text.ljust(c + 1)
            out.append(f"{esc(text[:c])}<mark>{esc(text[c])}</mark>"
                       f"{esc(text[c + 1:])}")
        else:
            out.append(esc(text))
    if at and at[0] > len(lines):
        out.append("<mark> </mark>")
    return "\n".join(out)


def why(trial: dict) -> str:
    """The first line of a complaint, without file positions."""
    for ln in trial.get("message", "").splitlines():
        ln = re.sub(r"^(\S+?:\d+(:\d+)?:|\S+: line \d+:|line \d+:)\s*", "",
                    ln)
        ln = re.sub(r"^((parse )?error:|a\.out:)\s*(line \d+:\s*)?", "", ln)
        if ln.strip():
            return ln.strip()
    return ""


def crash_name(trial: dict) -> str:
    status = trial["status"]
    return f"{SIGNALS.get(status, 'stopped by a signal')}, exit {status}"


def what_happened(trial: dict, expected: list) -> str:
    """The two screens at the top of an exhibit."""
    v = trial["verdict"]
    if v == "WRONG":
        got = f'<pre class="screen bad">{screen(trial["output"], trial["at"])}</pre>' \
            if trial["output"] else '<p class="screen bad">nothing at all</p>'
        head = "It prints"
    elif v == "REFUSED":
        head = "It refuses to compile"
        got = f'<pre class="screen bad wrap">{esc(why(trial))}</pre>'
    elif v == "CRASHED":
        head = "It crashes"
        shown = esc("\n".join(trial["output"])) + "\n" if trial["output"] else ""
        got = (f'<pre class="screen bad wrap">{shown}'
               f'{esc(why(trial) or crash_name(trial))}</pre>')
    else:
        head = KINDS.get(v, "It prints")
        got = f'<pre class="screen bad">{esc(chr(10).join(trial["output"]))}</pre>'
    want = screen(expected, trial.get("at"))
    return (f'<div class="screens"><div><h2>{head}</h2>{got}</div>'
            f'<div><h2>It should print</h2><pre class="screen">{want}</pre>'
            '</div></div>')


def cell(trial, culprit: bool) -> str:
    if not trial:
        return '<td class="none">not run</td>'
    v = trial["verdict"]
    if v == "RIGHT":
        return '<td class="ok">Right</td>'
    if v == "WRONG":
        shown = trial["output"][trial["at"][0] - 1:][:1] or [""]
        return (f'<td class="bad">Wrong <code>'
                f'{esc(shown[0]) or "(nothing)"}</code></td>')
    if v == "REFUSED":
        if culprit:
            return '<td class="bad">Refuses the program</td>'
        return '<td class="none">Lacks a feature it needs</td>'
    if v == "CRASHED":
        return f'<td class="bad">Crashes <small>{esc(crash_name(trial))}</small></td>'
    return f'<td class="bad">{KINDS[v]}</td>'


def table(ex: dict, data: dict) -> str:
    rows = []
    for cid, info in data["compilers"].items():
        guilty = cid in ex["culprits"]
        caught = ex["caught"].get(cid)
        now = ex["today"].get(cid)
        if caught:
            then = cell(caught, True).replace(
                "</td>", f' <small>({esc(caught["version"])})</small></td>')
        else:
            then = '<td class="none"></td>'
        version = f' <small>{esc(info["version"])}</small>' \
            if info["version"] else ""
        rows.append(f'<tr{" class=guilty" if guilty else ""}>'
                    f'<th scope="row">{esc(info["name"])}{version}</th>'
                    f'{then}{cell(now, guilty)}</tr>')
    return ('<div class="scroll"><table><thead><tr><th scope="col">Compiler'
            '</th><th scope="col">When it was caught</th>'
            f'<th scope="col">On {day(data["measured"])}</th></tr></thead>'
            f'<tbody>{"".join(rows)}</tbody></table></div>')


def listing(name: str, text: str) -> str:
    rows = "".join(f"<span>{esc(ln) or ' '}</span>\n"
                   for ln in text.rstrip("\n").split("\n"))
    return (f'<figure class="listing"><figcaption>{esc(name)}</figcaption>'
            f'<pre><code>{rows}</code></pre></figure>')


def cobolt_link(source: str) -> str:
    code = base64.urlsafe_b64encode(source.encode()).decode().rstrip("=")
    return f"{COBOLT}#src={code}"


def picture(ex: dict, label: str = "") -> str:
    return beetle(ex["id"], ex["wing"], ex["damage"],
                  ex["source"].count("\n"), label)


def page(title: str, description: str, path: str, body: str, up: str) -> str:
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(description)}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(description)}">
<meta property="og:type" content="website">
<meta property="og:url" content="{URL}{path}">
<meta property="og:image" content="{URL}preview.png">
<meta name="twitter:card" content="summary_large_image">
<link rel="canonical" href="{URL}{path}">
<link rel="icon" href="{up}icon.svg" type="image/svg+xml">
<link rel="preload" href="{up}fonts/schibsted-grotesk-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{up}style.css">
</head>
<body>
{body}
<footer class="foot">
<p>Built from <a href="{REPO}">cobolverse/bug-museum</a>. Every verdict comes
from running the program, and is decided by <a href="{REPO}/blob/main/src/lib/VERDICT.cbl">a
COBOL program</a>.</p>
<p><a href="{up}data/museum.json">The data</a> &middot;
<a href="{REPO}/blob/main/CONTRIBUTING.md">Donate a bug</a> &middot;
<a href="https://cobolverse.github.io/">More from the cobolverse</a></p>
</footer>
</body>
</html>
"""


def card(ex: dict) -> str:
    return (f'<li class="card" data-status="{ex["status"]}" '
            f'data-kind="{ex["damage"]}">'
            f'<a href="exhibit/{esc(ex["id"])}/">{picture(ex)}'
            f'<span class="label"><b>{prose(ex["title"])}</b>'
            f'<i>{esc(ex["species"])}</i>'
            f'<span class="facts"><span class="{ex["status"]}">'
            f'{STATUS[ex["status"]]}</span> '
            f'<span>No. {ex["number"]}</span></span></span></a></li>')


def front(data: dict) -> str:
    exhibits = data["exhibits"]

    def count(key, value):
        return sum(1 for e in exhibits if e[key] == value)

    real = [e for e in exhibits if e["status"] != "innocent"]
    kinds = [k for k in KINDS if any(e["damage"] == k for e in real)]
    states = [s for s in STATUS if count("status", s)]
    guide = [("WRONG", "One mark out of place", "The program ran and printed "
              "a wrong answer. Nothing warned anybody."),
             ("CRASHED", "A broken wing", "The compiled program crashed."),
             ("REFUSED", "Legs folded", "The compiler turned away a correct "
              "program."),
             ("", "Only an outline", "It looked like a bug and wasn\u2019t.")]
    key = "".join(
        "<li>" + beetle("key-spots", "false-alarms" if not dmg else "gcobol",
                        dmg, 16)
        + f"<div><b>{head}</b><span>{text}</span></div></li>"
        for dmg, head, text in guide)
    buttons = "".join(
        f'<button type="button" data-group="{g}" data-value="{v}" '
        f'aria-pressed="false">{name} <span>{n}</span></button>'
        for g, v, name, n in
        [("status", s, STATUS[s], count("status", s)) for s in states
         if s != "innocent"]
        + [("kind", k, KINDS[k], sum(e["damage"] == k for e in real))
           for k in kinds])
    rooms = []
    for wing, (name, intro) in ROOMS.items():
        inside = [e for e in exhibits if e["wing"] == wing]
        if inside:
            rooms.append(
                f'<section class="room" id="{wing}"><header><h2>{name}</h2>'
                f'<p>{prose(intro)}</p></header><ul class="drawer">'
                f'{"".join(card(e) for e in inside)}</ul></section>')
    versions = ", ".join(f'{c["name"]} <small>{esc(c["version"])}</small>'
                         for c in data["compilers"].values() if c["version"])
    alive, gone = count("status", "alive"), count("status", "extinct")
    summary = (f"{len(real)} real bugs from COBOL compilers, each with the "
               "smallest program that shows it and the story of how it was "
               "found.")
    body = f"""<header class="wall">
<div class="wrap">
<p class="crumb"><a href="https://cobolverse.github.io/">cobolverse</a></p>
<h1>The Compiler<br>Bug Museum</h1>
<p class="lede">Each of these made a COBOL compiler print a wrong answer, crash,
or turn away a good program. Most were found by programs that write random
programs. Each one is pinned next to the smallest program that still shows it.</p>
<p class="count"><b>{alive}</b> still alive <b>{gone}</b> extinct</p>
</div>
<div class="hero" aria-hidden="true">{"".join(picture(e) for e in pick_hero(exhibits))}</div>
</header>
<main class="wrap">
<section class="key"><h2>How to read a beetle</h2><ul>{key}</ul>
<p>The colour is the room. A longer program makes a bigger beetle.</p></section>
<div class="filters" role="group" aria-label="Show only" hidden>{buttons}
<span id="shown" role="status"></span></div>
{"".join(rooms)}
<section class="about"><h2>How a bug gets a label</h2>
<p>Every program here goes through six compilers whenever this page is built:
{versions}. A bug is alive if a compiler that had it still gets the program
wrong, and extinct once they all get it right. Nobody edits that by hand.</p>
<p>The right answers come from the COBOL standard, and GnuCOBOL confirms them
except in its own room. Last checked on {day(data["measured"])}.</p></section>
</main>
<script src="app.js"></script>"""
    return page(NAME, summary, "", body, "")


def pick_hero(exhibits: list) -> list:
    """Three beetles for the wall: one of each kind of damage, if there."""
    chosen = []
    for damage in ("CRASHED", "REFUSED", "WRONG"):
        some = [e for e in exhibits
                if e["damage"] == damage and e["status"] != "innocent"
                and e["wing"] not in {c["wing"] for c in chosen}]
        chosen += some[:1]
    return chosen


def exhibit_page(ex: dict, data: dict) -> str:
    every = data["exhibits"]
    i = ex["number"] - 1
    before, after = every[i - 1], every[(i + 1) % len(every)]
    first = next(iter(ex["caught"].values()))
    room = ROOMS[ex["wing"]][0]
    story = "".join(f"<p>{prose(p)}</p>" for p in ex["story"])
    links = "".join(f'<li><a href="{esc(k["url"])}">{esc(k["text"])}</a></li>'
                    for k in ex["links"])
    files = "".join(listing(name, text)
                    for name, text in ex["copybooks"].items())
    flags = ""
    if ex["flags"]:
        options = sorted({f for fs in ex["flags"].values() for f in fs})
        flags = (f'<p class="note">gcobol is run with <code>'
                 f'{esc(" ".join(options))}</code>.</p>')
    live = "" if ex["copybooks"] else (
        f'<p class="note"><a href="{esc(cobolt_link(ex["source"]))}">Open it '
        'in cobolt</a> to edit it and see the Rust that cobol2rust makes of '
        'it.</p>')
    names = " and ".join(dict.fromkeys(
        data["compilers"][c]["name"].split()[0] for c in ex["culprits"]))
    body = f"""<header class="wall slim"><div class="wrap"><p class="crumb">
<a href="../../">{NAME}</a> <span aria-hidden="true">/</span>
<a href="../../#{ex["wing"]}">{room}</a></p></div></header>
<main class="wrap exhibit">
<div class="top"><div class="mount">{picture(ex, "Drawing of the bug as a beetle")}</div>
<div class="plate"><h1>{prose(ex["title"])}</h1>
<p class="species"><i>{esc(ex["species"])}</i></p>
<dl><div><dt>State</dt><dd><span class="{ex["status"]}">{STATUS[ex["status"]]}</span></dd></div>
<div><dt>Seen in</dt><dd>{esc(names)}</dd></div>
<div><dt>Collected</dt><dd>{day(ex["found"])}</dd></div>
<div><dt>Found by</dt><dd>{prose(ex["found_by"])}</dd></div></dl></div></div>
{what_happened(first, ex["expected"])}
<div class="cols"><section class="story"><h2>What happened</h2>{story}
<ul class="links">{links}</ul></section>
<section class="code"><h2>The smallest program</h2>
{listing("repro.cbl", ex["source"])}{files}
{live}</section></div>
<section><h2>Every compiler&rsquo;s answer</h2>{table(ex, data)}{flags}</section>
<nav class="next" aria-label="Other exhibits">
<a href="../{esc(before["id"])}/"><small>Previous</small>{prose(before["title"])}</a>
<a href="../{esc(after["id"])}/"><small>Next</small>{prose(after["title"])}</a></nav>
</main>"""
    summary = re.sub("`", "", ex["story"][0])
    if len(summary) > 180:
        summary = summary[:177].rsplit(" ", 1)[0] + "..."
    return page(f'{ex["title"]} | {NAME}', summary,
                f'exhibit/{ex["id"]}/', body, "../../")


def render(data: dict, out: Path, site: Path) -> None:
    if out.exists():
        shutil.rmtree(out)
    shutil.copytree(site, out)
    (out / "data").mkdir(exist_ok=True)
    (out / "data/museum.json").write_text(json.dumps(data, indent=1) + "\n")
    (out / "index.html").write_text(front(data))
    for ex in data["exhibits"]:
        folder = out / "exhibit" / ex["id"]
        folder.mkdir(parents=True)
        (folder / "index.html").write_text(exhibit_page(ex, data))
    icon = beetle("key-spots", "gcobol", "WRONG", 26).replace(
        "<svg ", '<svg xmlns="http://www.w3.org/2000/svg" ', 1)
    (out / "icon.svg").write_text(icon + "\n")
