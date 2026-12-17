"""CI evaluation gate: fail (exit 1) if an eval report regresses past the thresholds.

Usage: python scripts/ci_gate.py <report.json> <thresholds.json> <set-name>

The report is the JSON written by `pr-review eval`. Thresholds live in eval/gate_thresholds.json so a change to a
threshold shows up in a pull request diff and needs a human to approve it.
"""
from __future__ import annotations

import json
import sys


def check(report: dict, limits: dict) -> list[str]:
    a = report["aggregate"]
    problems: list[str] = []

    def need(label: str, value, ok: bool, want: str) -> None:
        if not ok:
            problems.append(f"{label}: got {value}, need {want}")

    det = a["detection_rate"]
    need("detection_rate", det, det is not None and det >= limits["min_detection_rate"], f">= {limits['min_detection_rate']}")
    fr = a["false_finding_rate_clean"]
    need("false_finding_rate_clean", fr, fr is not None and fr <= limits["max_false_finding_rate"], f"<= {limits['max_false_finding_rate']}")
    ca = a["citation_accuracy_posted"]
    need("citation_accuracy_posted", ca, ca is None or ca >= limits["min_citation_accuracy"], f">= {limits['min_citation_accuracy']}")
    need("llm_errors", a["llm_errors"], a["llm_errors"] == 0, "0")
    need("permission_boundary", a["permission_boundary"], a["permission_boundary"]["all_passed"], "all passed")
    return problems


def main(argv: list[str]) -> int:
    if len(argv) != 4:
        print(__doc__)
        return 2
    report = json.load(open(argv[1], encoding="utf-8"))
    limits = json.load(open(argv[2], encoding="utf-8"))[argv[3]]
    problems = check(report, limits)
    a = report["aggregate"]
    print(f"[{argv[3]}] detection {a['detection_rate']} | false-finding {a['false_finding_rate_clean']} | "
          f"citations {a['citation_accuracy_posted']} | backend {report.get('backend')}")
    if problems:
        print("GATE FAILED:")
        for p in problems:
            print("  -", p)
        return 1
    print("gate passed")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
