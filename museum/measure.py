# SPDX-License-Identifier: MIT
"""Run the museum's exhibits through the compilers and collect verdicts.

An exhibit is a directory in exhibits/: exhibit.yaml (label and story),
repro.cbl (the program), expected.txt (what COBOL says it prints), and any
copybooks. Each compiler here takes a program to a Trial: did it compile,
what did it print, how did it exit. What the trial means is decided by
build/museum-judge, the COBOL program in src/, never by this file.
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
EXHIBITS = ROOT / "exhibits"
JUDGE = ROOT / "build/museum-judge"
COMPILE_TIMEOUT = 120
RUN_TIMEOUT = 10
MAX_LINES, MAX_COLUMNS = 20, 120     # what the judge's record holds
WINGS = ("gcobol", "gnucobol", "cobol2rust", "shared", "ferrobol",
         "ourobol", "false-alarms")
COMPILERS = {                        # id: name on the page, in table order
    "gnucobol": "GnuCOBOL",
    "gcobol-15": "gcobol 15",
    "gcobol-16": "gcobol 16",
    "cobol2rust": "cobol2rust",
    "ferrobol": "ferrobol",
    "ourobol": "ourobol",
}
# GnuCOBOL's default C flags repeat -D_FORTIFY_SOURCE and gcc warns.
os.environ.setdefault("COB_CFLAGS", "-pipe")


class ExhibitError(Exception):
    """An exhibit, or a trial of it, that the museum can't show."""


@dataclass
class Trial:
    """One program through one compiler."""
    compile_rc: int = 0
    run_rc: int = 0              # as a shell reports it: 128+N for signal N
    timed_out: bool = False
    stdout: str = ""
    message: str = ""            # the compiler's complaint, or the runtime's
    verdict: str = ""
    line: int = 0                # where WRONG output first differs
    column: int = 0

    def as_dict(self) -> dict:
        d = {"verdict": self.verdict, "output": lines_of(self.stdout)}
        if self.verdict == "WRONG":
            d["at"] = [self.line, self.column]
        if self.verdict not in ("RIGHT", "WRONG"):
            d["message"] = self.message
            d["status"] = self.compile_rc or self.run_rc
        return d


@dataclass
class Exhibit:
    id: str
    folder: Path
    number: int
    title: str
    species: str
    wing: str
    found: str
    found_by: str
    culprits: dict
    story: list
    links: list
    flags: dict = field(default_factory=dict)

    @property
    def source(self) -> str:
        return (self.folder / "repro.cbl").read_text()

    @property
    def expected(self) -> str:
        return (self.folder / "expected.txt").read_text()

    @property
    def copybooks(self) -> list[Path]:
        return sorted(self.folder.glob("*.cpy"))


def load(folder: Path) -> Exhibit:
    """Read one exhibit and refuse a mislabelled one."""
    try:
        data = yaml.safe_load((folder / "exhibit.yaml").read_text())
        ex = Exhibit(id=folder.name, folder=folder, **data)
        wanted = lines_of(ex.expected)
        ex.source
    except (OSError, TypeError, yaml.YAMLError) as e:
        raise ExhibitError(f"{folder.name}: {e}") from e
    if ex.wing not in WINGS:
        raise ExhibitError(f"{ex.id}: no wing called {ex.wing!r}")
    unknown = (set(ex.culprits) | set(ex.flags)) - set(COMPILERS)
    if unknown or not ex.culprits:
        raise ExhibitError(f"{ex.id}: culprits must be among "
                           + ", ".join(COMPILERS))
    if not wanted:
        raise ExhibitError(f"{ex.id}: expected.txt is empty")
    if not ex.story or not ex.links:
        raise ExhibitError(f"{ex.id}: needs a story and at least one link")
    return ex


def load_all(root: Path = EXHIBITS) -> list[Exhibit]:
    found = [load(p.parent) for p in root.glob("*/exhibit.yaml")]
    found.sort(key=lambda e: e.number)
    if [e.number for e in found] != list(range(1, len(found) + 1)):
        raise ExhibitError("exhibit numbers must run 1, 2, 3 ... with no "
                           "gaps or repeats")
    return found


# ---------------------------------------------------------------- running

def sh(cmd, cwd: Path, timeout: int):
    """(status, stdout, stderr, timed out); a signal N becomes 128+N."""
    try:
        r = subprocess.run([str(c) for c in cmd], cwd=cwd,
                           stdin=subprocess.DEVNULL, capture_output=True,
                           timeout=timeout)
    except subprocess.TimeoutExpired:
        return 124, "", f"stopped after {timeout} seconds", True
    rc = 128 - r.returncode if r.returncode < 0 else r.returncode
    return (rc, r.stdout.decode("latin-1"), r.stderr.decode("latin-1"),
            False)


def lines_of(text: str) -> list[str]:
    """The lines a program printed, as the judge takes them.

    Bytes that aren't printable ASCII become question marks, so a program
    that prints rubbish can still be shown and judged.
    """
    lines = text.split("\n")
    if lines[-1] == "":
        lines.pop()
    return ["".join(c if " " <= c <= "~" else "?" for c in ln)[:MAX_COLUMNS]
            for ln in lines[:MAX_LINES]]


def tidy(message: str, work: Path) -> str:
    """A compiler's complaint without temp paths, noise or repetition."""
    keep = []
    for ln in message.replace(str(work) + "/", "").splitlines():
        if ("_FORTIFY_SOURCE" in ln or "previous definition" in ln
                or not ln.strip()):
            continue
        ln = "".join(c if " " <= c <= "~" else "?" for c in ln.rstrip())
        if ln not in keep:
            keep.append(ln)
    return "\n".join(keep[:4])


def judge(trial: Trial, expected: str) -> Trial:
    """Fill in the verdict from build/museum-judge."""
    facts = [f"C {min(trial.compile_rc, 255)}", f"R {min(trial.run_rc, 255)}"]
    if trial.timed_out:
        facts.append("T")
    facts += [f"W|{ln}|" for ln in lines_of(expected)]
    facts += [f"G|{ln}|" for ln in lines_of(trial.stdout)]
    r = subprocess.run([str(JUDGE)], input="\n".join(facts) + "\n",
                       capture_output=True, text=True)
    if r.returncode != 0:
        raise ExhibitError(f"museum-judge: {r.stderr.strip()}")
    word, *where = r.stdout.split()
    trial.verdict = word
    if where:
        trial.line, trial.column = map(int, where)
    return trial


# ---------------------------------------------------------------- compilers

class Compiler:
    """How to get from repro.cbl to a finished run."""
    id = ""

    def version(self) -> str:
        """What to call this build, or "" when it isn't installed."""
        raise NotImplementedError

    def build(self, work: Path, flags: list):
        """Compile work/repro.cbl to work/a.out; (status, message)."""
        raise NotImplementedError

    def trial(self, work: Path, flags: list) -> Trial:
        rc, message = self.build(work, flags)
        if rc != 0:
            return Trial(compile_rc=rc, message=tidy(message, work))
        rc, out, err, late = sh([work / "a.out"], work, RUN_TIMEOUT)
        return Trial(run_rc=rc, timed_out=late, stdout=out,
                     message=tidy(err, work))


def first_line(cmd) -> str:
    if not shutil.which(str(cmd[0])):
        return ""
    rc, out, err, _ = sh(cmd, ROOT, 30)
    text = (out or err).strip().splitlines()
    return text[0] if rc == 0 and text else ""


def commit(checkout: Path) -> str:
    rc, out, _, _ = sh(["git", "-c", "safe.directory=*", "-C", checkout,
                        "rev-parse", "--short=7", "HEAD"], ROOT, 30)
    return out.strip() if rc == 0 else ""


class GnuCOBOL(Compiler):
    id = "gnucobol"

    def version(self):
        m = re.search(r"\d+\.\d+\S*", first_line(["cobc", "--version"]))
        return m.group(0) if m else ""

    def build(self, work, flags):
        rc, out, err, _ = sh(["cobc", "-x", *flags, "-o", "a.out",
                              "repro.cbl"], work, COMPILE_TIMEOUT)
        return rc, err or out


class GCobol(Compiler):
    def __init__(self, release: int):
        self.id = f"gcobol-{release}"

    def version(self):
        line = re.sub(r"\([^)]*\)", "", first_line([self.id, "--version"]))
        m = re.search(r"\d+\.\d+\.\d+", line)
        return m.group(0) if m else ""

    def build(self, work, flags):
        rc, out, err, _ = sh([self.id, *flags, "-o", "a.out", "repro.cbl"],
                             work, COMPILE_TIMEOUT)
        return rc, err or out


class Cobol2Rust(Compiler):
    id = "cobol2rust"

    def __init__(self, checkout: Path):
        self.dir = checkout

    def version(self):
        ok = (self.dir / "cobol2rust.py").exists() and shutil.which("rustc")
        return commit(self.dir) if ok else ""

    def build(self, work, flags):
        rc, out, err, _ = sh([sys.executable, self.dir / "cobol2rust.py",
                              "repro.cbl", "-o", "repro.rs", *flags],
                             work, COMPILE_TIMEOUT)
        if rc == 0:
            rc, out, err, _ = sh(["rustc", "-O", "-Awarnings", "-o", "a.out",
                                  "repro.rs"], work, COMPILE_TIMEOUT)
        return rc, err or out


class Ferrobol(Compiler):
    """ferrobol compiles and runs in one step, on its own VM."""
    id = "ferrobol"

    def __init__(self, checkout: Path):
        self.exe = checkout / "target/release/ferrobol"
        self.dir = checkout

    def version(self):
        return commit(self.dir) if self.exe.exists() else ""

    def trial(self, work, flags):
        rc, out, err, late = sh([self.exe, "repro.cbl", *flags], work,
                                RUN_TIMEOUT)
        # It says "compiled NAME (...)" on stderr once it has.
        compiled = re.search(r"^compiled .*\n?", err, re.M)
        if not compiled and not late:
            return Trial(compile_rc=rc or 1, message=tidy(err, work))
        err = err.replace(compiled.group(0), "") if compiled else err
        return Trial(run_rc=rc, timed_out=late, stdout=out,
                     message=tidy(err, work))


class Ourobol(Compiler):
    """ourobol reads ouro-in.cob and writes ouro-out.c, always."""
    id = "ourobol"

    def __init__(self, checkout: Path):
        self.dir = checkout

    def version(self):
        return commit(self.dir) if (self.dir / "build/ouro").exists() else ""

    def build(self, work, flags):
        shutil.copy(work / "repro.cbl", work / "ouro-in.cob")
        rc, out, err, _ = sh([self.dir / "build/ouro", *flags], work,
                             COMPILE_TIMEOUT)
        if rc == 0:
            rc, out, err, _ = sh(["cc", "-O1", "-w", "-I", self.dir / "rt",
                                  "-o", "a.out", "ouro-out.c"], work,
                                 COMPILE_TIMEOUT)
        return rc, err or out


def todays(deps: Path) -> list[Compiler]:
    """The compilers the page calls "today"."""
    return [GnuCOBOL(), GCobol(15), GCobol(16), Cobol2Rust(deps / "cobol2rust"),
            Ferrobol(deps / "ferrobol"), Ourobol(deps / "ourobol")]


def attempt(ex: Exhibit, compiler: Compiler) -> Trial:
    """One exhibit through one compiler, in an empty directory."""
    with tempfile.TemporaryDirectory(prefix="museum-") as tmp:
        work = Path(tmp)
        for f in [ex.folder / "repro.cbl", *ex.copybooks]:
            shutil.copy(f, work)
        return judge(compiler.trial(work, ex.flags.get(compiler.id, [])),
                     ex.expected)


def attempt_all(jobs, workers: int = 0) -> list[Trial]:
    """attempt() for each (exhibit, compiler) pair, in order."""
    with ThreadPoolExecutor(workers or os.cpu_count() or 2) as pool:
        return list(pool.map(lambda j: attempt(*j), jobs))
