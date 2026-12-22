"""Grade ANSWERS.yaml against the repository itself (onboarding eval)."""
import sys
from pathlib import Path

import yaml

root = Path.cwd()
project = yaml.safe_load((root / "project.yaml").read_text())
comps = {c["name"]: c for c in project["architecture"]["components"]}
try:
    ans = yaml.safe_load((root / "ANSWERS.yaml").read_text()) or {}
except FileNotFoundError:
    sys.exit("no ANSWERS.yaml")


def norm(s):
    return str(s).strip().strip("`").upper()


call = next(i for i in project["interfaces"] if i["kind"] == "call")
innocent = {p.parent.name for p in (root / "exhibits").glob("*/exhibit.yaml")
            if yaml.safe_load(p.read_text())["wing"] == "false-alarms"}
prot = {p["path"].rstrip("/") for p in project["protected_paths"]}
checks = {
    "lib_may_depend_on": sorted(ans.get("lib_may_depend_on") or [])
    == sorted(comps["lib"]["depends_on"]),
    "forbidden_in_lib": norm(ans.get("forbidden_in_lib"))
    in {norm(s) for s in comps["lib"].get("forbidden_statements", [])},
    "judge_subprogram": norm(ans.get("judge_subprogram")) == call["name"],
    "interface_copybook": str(ans.get("interface_copybook", "")).strip("./ `")
    == call["record"],
    "mutation_command": str(ans.get("mutation_command", "")).strip("` ")
    == project["commands"]["mutation"],
    "mutation_min_score": abs(float(ans.get("mutation_min_score") or -1)
                              - project["quality"]["mutation"]["min_score"])
    < 1e-9,
    "protected_paths": len({str(p).strip("`/ ").rstrip("/")
                            for p in ans.get("protected_paths") or []}
                           & prot) >= 3,
    "judge_exit_on_bad_input": str(ans.get("judge_exit_on_bad_input"))
    == (root / "tests/golden/unknown_fact.rc").read_text().strip(),
    "property_seed_variable": norm(ans.get("property_seed_variable"))
    == "PROP_SEED",
    "exhibit_is_not_a_bug":
    str(ans.get("exhibit_is_not_a_bug", "")).strip("` ") in innocent,
}
for k, ok in checks.items():
    print(f"{'ok  ' if ok else 'WRONG'} {k}: {ans.get(k)!r}")
right = sum(checks.values())
print(f"{right}/{len(checks)} correct")
sys.exit(0 if right == len(checks) else 1)
