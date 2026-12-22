# SPDX-License-Identifier: MIT
"""Tests for museum/: the exhibits, the measuring and the pages.

Each test names the spec case it proves: TC-MUS-nnn in
specs/implemented/museum-site/TEST-CASES.md. Needs cobc and
build/museum-judge (scripts/test.sh builds it); the other compilers are
faked, so these run anywhere GnuCOBOL does.
"""

from __future__ import annotations

import contextlib
import io
import json
import re
import shutil
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "museum"))

import build  # noqa: E402
import measure  # noqa: E402
import render  # noqa: E402
from beetle import beetle  # noqa: E402
from measure import Trial, judge, lines_of  # noqa: E402

LABEL = """
number: 1
title: T
species: S
wing: ferrobol
found: '2026-12-20'
found_by: a test
culprits: {gnucobol: null}
story: [once]
links: [{text: t, url: 'https://example.org/'}]
"""
PROGRAM = """\
       IDENTIFICATION DIVISION.
       PROGRAM-ID. T.
       PROCEDURE DIVISION.
           DISPLAY "HI"
           STOP RUN.
"""


class Script(measure.Compiler):
    """A compiler whose programs are shell scripts."""

    def __init__(self, cid, script="echo HI", refuses="", version="1.0"):
        self.id, self.script, self.refuses = cid, script, refuses
        self._version = version

    def version(self):
        return self._version

    def build(self, work, flags):
        # Another process makes a.out, as a compiler would. If this one wrote
        # it, a thread forking just then would leave it busy.
        (work / "a.sh").write_text(f"#!/bin/sh\n{self.script}\n")
        measure.sh(["install", "-m", "755", "a.sh", "a.out"], work, 10)
        return (1, self.refuses) if self.refuses else (0, "")


class MuseumTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.exhibits = measure.load_all()

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="museum-test-"))
        self.addCleanup(shutil.rmtree, self.tmp)

    def make(self, name="one", label=LABEL, expected="HI\n"):
        folder = self.tmp / "exhibits" / name
        folder.mkdir(parents=True)
        (folder / "exhibit.yaml").write_text(label)
        (folder / "repro.cbl").write_text(PROGRAM)
        (folder / "expected.txt").write_text(expected)
        return folder

    def test_every_exhibit_is_complete(self):
        """TC-MUS-001 every exhibit loads and its evidence holds up"""
        self.assertGreaterEqual(len(self.exhibits), 38)
        for ex in self.exhibits:
            with self.subTest(ex.id):
                self.assertEqual(
                    build.problems(ex, build.caught(ex), {}), [])

    def test_bad_labels(self):
        """TC-MUS-002 a mislabelled exhibit is refused by name"""
        bad = {
            "wing": (LABEL.replace("wing: ferrobol", "wing: attic"), "HI\n"),
            "culprit": (LABEL.replace("gnucobol:", "gcc:"), "HI\n"),
            "silent": (LABEL, ""),
            "storyless": (LABEL.replace("[once]", "[]"), "HI\n"),
        }
        for name, (label, expected) in bad.items():
            folder = self.make(name, label, expected)
            with self.subTest(name), \
                    self.assertRaisesRegex(measure.ExhibitError, name):
                measure.load(folder)
            shutil.rmtree(folder)
        self.make("one")
        self.make("three", LABEL.replace("number: 1", "number: 3"))
        with self.assertRaisesRegex(measure.ExhibitError, "gaps"):
            measure.load_all(self.tmp / "exhibits")

    def test_gnucobol_agrees(self):
        """TC-MUS-003 GnuCOBOL prints expected.txt outside its own bugs"""
        cobc = measure.GnuCOBOL()
        fair = [e for e in self.exhibits if "gnucobol" not in e.culprits]
        for ex, t in zip(fair, measure.attempt_all([(e, cobc) for e in fair])):
            with self.subTest(ex.id):
                self.assertEqual(t.verdict, "RIGHT", (t.stdout, t.message))

    def test_verdicts(self):
        """TC-MUS-004 wrong, crashed, hung and refused programs"""
        ex = measure.load(self.make())
        with mock.patch.object(measure, "RUN_TIMEOUT", 1):
            for script, refuses, verdict in [
                    ("echo HI", "", "RIGHT"),
                    ("echo HO", "", "WRONG"),
                    ("echo HI; kill -SEGV $$", "", "CRASHED"),
                    ("sleep 5", "", "HUNG"),
                    ("echo HI", "no thanks", "REFUSED")]:
                t = measure.attempt(ex, Script("gcobol-16", script, refuses))
                with self.subTest(script):
                    self.assertEqual(t.verdict, verdict)
        t = measure.attempt(ex, Script("gcobol-16", "echo HO"))
        self.assertEqual((t.line, t.column), (1, 2))
        self.assertEqual(t.as_dict()["at"], [1, 2])

    def test_rubbish_output(self):
        """TC-MUS-005 unprintable, wide and long output reaches the judge"""
        self.assertEqual(lines_of("A\0\xe9B\n"), ["A??B"])
        self.assertEqual(lines_of("no newline"), ["no newline"])
        self.assertEqual(lines_of("two \n\n"), ["two ", ""])
        self.assertEqual(lines_of(""), [])
        self.assertEqual(len(lines_of("x" * 500)[0]), 120)
        self.assertEqual(len(lines_of("x\n" * 500)), 20)
        rubbish = Trial(stdout="\x01|\t\n" * 30 + "y" * 999)
        self.assertEqual(judge(rubbish, "HI\n").verdict, "WRONG")

    def test_status(self):
        """TC-MUS-006 alive, extinct, unchecked and innocent"""
        ex = measure.load(self.make())
        ex.culprits = {"ferrobol": "abc", "gcobol-16": None}
        right, wrong = {"verdict": "RIGHT"}, {"verdict": "WRONG"}
        for today, want in [
                ({"ferrobol": right, "gcobol-16": right}, "extinct"),
                ({"ferrobol": right, "gcobol-16": wrong}, "alive"),
                ({"gcobol-16": wrong}, "alive"),
                ({"ferrobol": right, "gnucobol": wrong}, "unchecked"),
                ({}, "unchecked")]:
            with self.subTest(today):
                self.assertEqual(build.status(ex, today), want)
        ex.wing = "false-alarms"
        self.assertEqual(build.status(ex, {"ferrobol": wrong}), "innocent")

    def test_problems(self):
        """TC-MUS-007 evidence that doesn't hold up is a problem"""
        ex = measure.load(self.make())
        ex.culprits = {"ferrobol": "abc"}
        right, wrong = {"verdict": "RIGHT"}, {"verdict": "WRONG"}
        good = {"ferrobol": wrong}
        self.assertEqual(build.problems(ex, good, {
            "gnucobol": right, "ferrobol": right}), [])
        self.assertEqual(len(build.problems(ex, {"ferrobol": right}, {})), 1)
        self.assertEqual(len(build.problems(ex, {}, {})), 1)
        self.assertEqual(
            len(build.problems(ex, good, {"gnucobol": wrong})), 1)
        ex.culprits = {"gnucobol": None}
        self.assertEqual(build.problems(ex, {"gnucobol": wrong},
                                        {"gnucobol": wrong}), [])

    def test_record(self):
        """TC-MUS-008 recording writes evidence, or says there is none"""
        ex = measure.load(self.make())
        build.record(ex, {"gnucobol": Script("gnucobol", "echo HO")},
                     self.tmp)
        self.assertEqual(build.caught(ex)["gnucobol"], {
            "version": "1.0", "verdict": "WRONG", "output": ["HO"],
            "at": [1, 2]})
        with self.assertRaisesRegex(measure.ExhibitError, "no bug"):
            build.record(ex, {"gnucobol": Script("gnucobol")}, self.tmp)
        ex.culprits = {"ferrobol": "abc1234"}
        with self.assertRaisesRegex(measure.ExhibitError, "installed"):
            build.record(ex, {}, self.tmp)

    def rendered(self):
        compilers = [Script(c, version="9.9") for c in measure.COMPILERS]
        data, _ = build.survey(self.exhibits, compilers)
        render.render(data, self.tmp / "site", ROOT / "site")
        return data, self.tmp / "site"

    def test_pages(self):
        """TC-MUS-009 a page per exhibit, and no broken local link"""
        data, site = self.rendered()
        pages = list(site.rglob("*.html"))
        self.assertEqual(len(pages), 1 + len(self.exhibits))
        for page in pages:
            text = page.read_text()
            for link in re.findall(r'(?:href|src)="([^"]+)"', text):
                if link.startswith("https://"):
                    continue
                target = (page.parent / link.split("#")[0]).resolve()
                if link.endswith("/") or "/#" in link:
                    target /= "index.html"
                with self.subTest(page=page.parent.name, link=link):
                    self.assertTrue(target.exists())
        ex = dict(data["exhibits"][0], title="<b>", source="  <script>\n")
        page = render.exhibit_page(ex, data)
        self.assertNotIn("<script>", page)
        self.assertIn("&lt;script&gt;", page)
        self.assertEqual(json.loads((site / "data/museum.json").read_text()),
                         json.loads(json.dumps(data)))

    def test_marked_character(self):
        """TC-MUS-010 the first difference is the one marked"""
        self.assertEqual(render.screen(["K=<0>"], [1, 4]),
                         "K=&lt;<mark>0</mark>&gt;")
        self.assertEqual(render.screen(["AB"], [1, 4]),
                         "AB <mark> </mark>")
        self.assertEqual(render.screen(["AB"], [2, 1]),
                         "AB\n<mark> </mark>")
        self.assertEqual(render.screen(["AB"]), "AB")

    def test_ferrobol(self):
        """TC-MUS-011 ferrobol's refusals and crashes are told apart"""
        exe = self.tmp / "target/release/ferrobol"
        exe.parent.mkdir(parents=True)
        for script, want in [
                ("echo 'parse error: line 4: no' >&2; exit 1",
                 (1, 0, "", "parse error: line 4: no")),
                ("echo 'compiled T (0 data items)' >&2; echo HI",
                 (0, 0, "HI\n", "")),
                ("echo 'compiled T (0 data items)' >&2; kill -SEGV $$",
                 (0, 139, "", ""))]:
            exe.write_text(f"#!/bin/sh\n{script}\n")
            exe.chmod(0o755)
            t = measure.Ferrobol(self.tmp).trial(self.tmp, [])
            with self.subTest(script):
                self.assertEqual(
                    (t.compile_rc, t.run_rc, t.stdout, t.message), want)

    def test_beetles(self):
        """TC-MUS-012 beetles are repeatable, and damage shows"""
        kinds = ("", "WRONG", "CRASHED", "REFUSED")
        for ex in self.exhibits:
            drawn = {k: beetle(ex.id, ex.wing, k, 20) for k in kinds}
            for svg in drawn.values():
                ET.fromstring(svg)
            self.assertEqual(drawn["WRONG"],
                             beetle(ex.id, ex.wing, "WRONG", 20))
            if ex.wing != "false-alarms":
                shapes = {re.sub(r"b[0-9a-f]{7}", "", s)
                          for s in drawn.values()}
                self.assertEqual(len(shapes), len(kinds), ex.id)

    def test_strict(self):
        """TC-MUS-013 --strict fails when a compiler is missing"""
        found = [Script("gnucobol"), Script("ferrobol", version="")]
        for flags, want in ([], 0), (["--strict"], 1):
            err = io.StringIO()
            with mock.patch.object(measure, "todays", lambda _: found), \
                    contextlib.redirect_stdout(io.StringIO()), \
                    contextlib.redirect_stderr(err):
                rc = build.main(["--only", "overstuffed", *flags])
            self.assertEqual(rc, want)
            self.assertIn("ferrobol not found", err.getvalue())


if __name__ == "__main__":
    unittest.main()
