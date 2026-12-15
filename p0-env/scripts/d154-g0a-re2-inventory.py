"""D-154 G0a structural inventory for one RCAEval RE2 system.

Checks only data structure and the normal-control preconditions of D-154
(option B): separate runs and >= 600 s usable pre-injection data. It reads
post-injection rows only to measure record length; it never reads
post-injection metric values, so no SLO or manifestation information leaks
before thresholds are frozen.

Usage: python -I d154-g0a-re2-inventory.py <system_dir> <out_json> [entry_service]

entry_service is the user-facing service prefix (default "front-end" for
Sock Shop; "frontend" for Online Boutique). Only numeric case directories
(<service>_<fault>/<rep>) are read; other directories are listed as skipped.
"""
import csv
import json
import statistics
import sys
from pathlib import Path

PRE_MIN_S = 600
USER_SUFFIXES = ["latency-50", "latency-90", "error", "workload"]
USER_COLS: list = []


def read_case(case_dir: Path):
    inject = int((case_dir / "inject_time.txt").read_text().strip())
    with open(case_dir / "simple_metrics.csv", newline="", encoding="utf-8") as fh:
        reader = csv.reader(fh)
        header = next(reader)
        tcol = header.index("time")
        ucols = {c: header.index(c) for c in USER_COLS if c in header}
        times, pre_missing, pre_rows, empty_time = [], {c: 0 for c in ucols}, 0, 0
        for row in reader:
            if not row or tcol >= len(row) or not row[tcol].strip():
                empty_time += 1
                continue
            t = float(row[tcol])
            times.append(t)
            if t < inject:
                pre_rows += 1
                for c, i in ucols.items():
                    if row[i].strip() in ("", "nan", "NaN"):
                        pre_missing[c] += 1
    diffs = [b - a for a, b in zip(times, times[1:])]
    return {
        "case": f"{case_dir.parent.name}/{case_dir.name}",
        "root_cause_service": case_dir.parent.name.rsplit("_", 1)[0],
        "fault": case_dir.parent.name.rsplit("_", 1)[1],
        "inject_time": inject,
        "start": times[0],
        "end": times[-1],
        "rows": len(times),
        "rows_empty_time": empty_time,
        "step_median_s": statistics.median(diffs),
        "step_max_s": max(diffs),
        "pre_injection_s": inject - times[0],
        "post_injection_s": times[-1] - inject,
        "pre_rows": pre_rows,
        "user_cols_present": sorted(ucols),
        "user_cols_missing": [c for c in USER_COLS if c not in ucols],
        "pre_missing_frac": {c: (pre_missing[c] / pre_rows if pre_rows else None)
                             for c in ucols},
    }


def main():
    root, out = Path(sys.argv[1]), Path(sys.argv[2])
    entry = sys.argv[3] if len(sys.argv) > 3 else "front-end"
    USER_COLS[:] = [f"{entry}_{s}" for s in USER_SUFFIXES]
    dirs = [d for d in root.glob("*/*") if d.is_dir()]
    skipped = sorted(str(d.relative_to(root)) for d in dirs if not d.name.isdigit())
    cases = sorted((read_case(d) for d in dirs if d.name.isdigit()),
                   key=lambda c: c["start"])
    overlaps = []
    for prev, cur in zip(cases, cases[1:]):
        if cur["start"] < prev["end"]:
            overlaps.append({"case": cur["case"], "prev": prev["case"],
                             "overlap_s": prev["end"] - cur["start"],
                             "cur_start_before_prev_inject": cur["start"] < prev["inject_time"]})
    pre = [c["pre_injection_s"] for c in cases]
    summary = {
        "system": root.name,
        "entry_service": entry,
        "skipped_dirs": skipped,
        "n_cases": len(cases),
        "faults": sorted({c["fault"] for c in cases}),
        "services": sorted({c["root_cause_service"] for c in cases}),
        "step_median_s_values": sorted({c["step_median_s"] for c in cases}),
        "step_max_s_max": max(c["step_max_s"] for c in cases),
        "pre_injection_s": {"min": min(pre), "median": statistics.median(pre), "max": max(pre)},
        "cases_pre_ge_600s": sum(p >= PRE_MIN_S for p in pre),
        "post_injection_s": {"min": min(c["post_injection_s"] for c in cases),
                             "max": max(c["post_injection_s"] for c in cases)},
        "user_cols_missing_any_case": sorted({m for c in cases for m in c["user_cols_missing"]}),
        "pre_missing_frac_max": {col: max((c["pre_missing_frac"].get(col) or 0) for c in cases)
                                 for col in USER_COLS},
        "cases_with_empty_time_rows": sum(c["rows_empty_time"] > 0 for c in cases),
        "n_overlaps": len(overlaps),
        "overlaps": overlaps,
        "precondition_1_separate_runs": len(overlaps) == 0,
        "precondition_2_pre_ge_600s_all": all(p >= PRE_MIN_S for p in pre),
        "cases": cases,
    }
    out.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({k: v for k, v in summary.items() if k not in ("cases", "overlaps")},
                     indent=2, ensure_ascii=False))
    print("first_overlaps", json.dumps(overlaps[:5], indent=1))


if __name__ == "__main__":
    main()
