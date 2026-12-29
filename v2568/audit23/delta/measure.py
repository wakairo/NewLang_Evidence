"""Measure the assurance delta for the fixed December change."""
import argparse
import ctypes as ct
import hashlib
import json
import pathlib
import subprocess
import time


SIZE_MAX = (1 << (ct.sizeof(ct.c_size_t) * 8)) - 1
CHOICES = (*range(14), SIZE_MAX)
PERIODS = [(first, last) for first in CHOICES for last in CHOICES]
SINGLE_MONTHS = [(month, month + 1) for month in range(12)]
MONTH_TO_ROW = {str(i): i + 1 for i in range(12)}
AMOUNTS = [128870, 130000, 6570, *([0] * 8), 1]
PANK_SHA = "433036e51514683d41f13bd207f151797f67703988e36de7e8abb4dbe2afc89e"
C_SHA = "2527eebfbd657df307b5692617090c4ee818028f7d3cbc81b33147f52ab6e449"
COMPILER_SHA = "f1106c27ecebea8aea411636e7c5c007b4891cf70d8d3409d1f2cf5ba8af04b9"
CSV_SHA = "3a1ccfc2776419ffe39d42a6d1900b8f4041a038e20acf668d926ccb7a65bb78"


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def timed(action, *args, **kwargs):
    start = time.perf_counter()
    result = action(*args, **kwargs)
    return result, 1000 * (time.perf_counter() - start)


def native(so, name, input_args):
    function = getattr(ct.CDLL(str(so)), name)
    function.argtypes = [*input_args, ct.c_size_t, ct.c_size_t, ct.POINTER(ct.c_int64)]
    function.restype = ct.c_bool
    return function


def run_cases(function, inputs, periods):
    values = {}
    for first, last in periods:
        amount = ct.c_int64(-1)
        accepted = function(*inputs, first, last, ct.byref(amount))
        values[first, last] = accepted, amount.value
    return values


def verify(values, amounts):
    prefix = [0]
    for amount in amounts:
        prefix.append(prefix[-1] + amount)
    for (first, last), actual in values.items():
        valid = first <= last <= 12
        expected = valid, prefix[last] - prefix[first] if valid else -1
        assert actual == expected, (first, last, expected, actual)


def rows(values):
    return [(first, last, accepted, amount) for (first, last), (accepted, amount) in values.items()]


def reconsider(function, basis, after, record, source):
    if record.get("source_sha256") != source or record.get("month_to_row") != MONTH_TO_ROW:
        return {"scope": "unknown", "missing_rows": sorted(set(MONTH_TO_ROW) - set(record.get("month_to_row", {}))),
                "checked": run_cases(function, after, PERIODS)}
    points = run_cases(function, after, SINGLE_MONTHS)
    assert all(accepted for accepted, _ in points.values())
    changed_months = [month for month, period in enumerate(SINGLE_MONTHS) if points[period] != basis[period]]
    affected = [p for p in PERIODS if p[0] <= p[1] <= 12 and any(p[0] <= m < p[1] for m in changed_months)]
    seen = points | run_cases(function, after, [p for p in affected if p not in points])
    return {"scope": "finite", "months": changed_months, "affected": affected, "checked": seen}


def measure(function, before, after, before_amounts, after_amounts, manifest):
    basis, baseline_ms = timed(run_cases, function, before, PERIODS)
    verify(basis, before_amounts)
    source = manifest["source_sha256"]
    decided, scoped_ms = timed(reconsider, function, basis, after, manifest, source)
    assert decided["scope"] == "finite" and decided["months"] == [11] and len(decided["affected"]) == 12
    seen = decided["checked"]
    with_missing = manifest | {"month_to_row": {month: row for month, row in MONTH_TO_ROW.items() if month != "11"}}
    missing, fallback_ms = timed(reconsider, function, basis, after, with_missing, source)
    assert missing["scope"] == "unknown" and missing["missing_rows"] == ["11"]
    crosscheck, crosscheck_ms = timed(run_cases, function, after, list(reversed(PERIODS)))
    verify(missing["checked"], after_amounts)
    verify(crosscheck, after_amounts)
    assert basis | seen == missing["checked"] == crosscheck
    assert set(decided["affected"]) == {p for p in PERIODS if basis[p] != crosscheck[p]}
    return {
        "baseline_calls": len(basis), "baseline_ms": baseline_ms,
        "changed_months_1_based": [month + 1 for month in decided["months"]],
        "affected_windows": len(decided["affected"]), "verified_with_complete_record": len(seen),
        "retained_results_without_call": len(basis) - len(seen), "scoped_ms": scoped_ms,
        "missing_dependency": missing["missing_rows"], "missing_scope": missing["scope"],
        "fallback_calls": len(missing["checked"]), "fallback_ms": fallback_ms,
        "crosscheck_calls": len(crosscheck), "crosscheck_ms": crosscheck_ms,
        "before": rows(basis), "after": rows(crosscheck), "selectively_checked": rows(seen),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("measurements", type=pathlib.Path)
    parser.add_argument("compiler", type=pathlib.Path)
    parser.add_argument("reference", type=pathlib.Path)
    args = parser.parse_args()
    root = args.measurements
    window = root / "window"
    original = window / "december.csv"
    source = {
        "compiler": digest(args.compiler), "Pank": digest(window / "window.nl"),
        "C": digest(args.reference), "input_before": digest(original),
    }
    assert source == {"compiler": COMPILER_SHA, "Pank": PANK_SHA, "C": C_SHA, "input_before": CSV_SHA}
    before = original.read_bytes()
    assert before.count(b",meals,0.01,last day\n") == 1
    after = before.replace(b",meals,0.01,last day\n", b",meals,0.02,last day\n")
    source["input_after"] = hashlib.sha256(after).hexdigest()
    after_amounts = [*AMOUNTS[:-1], 2]
    manifest = {"source_sha256": source, "month_to_row": MONTH_TO_ROW}

    build_times = {}
    for language, file in (("Pank", window / "library.c"), ("C", args.reference)):
        _, build_times[language] = timed(subprocess.run,
            ["gcc-14", "-std=c17", "-O2", "-pedantic-errors", "-shared", "-fPIC", file,
             "-o", root / f"{language}.so"], check=True)
    run_pank = native(root / "Pank.so", "expense_total", [ct.POINTER(ct.c_uint8), ct.c_size_t])
    run_c = native(root / "C.so", "reference_total", [ct.POINTER(ct.c_int64)])
    before_csv = (ct.c_uint8 * len(before)).from_buffer_copy(before), len(before)
    after_csv = (ct.c_uint8 * len(after)).from_buffer_copy(after), len(after)
    before_months = ((ct.c_int64 * 12)(*AMOUNTS),)
    after_months = ((ct.c_int64 * 12)(*after_amounts),)
    results = {
        "Pank": measure(run_pank, before_csv, after_csv, AMOUNTS, after_amounts, manifest),
        "C": measure(run_c, before_months, after_months, AMOUNTS, after_amounts, manifest),
    }
    for phase in ("before", "after", "selectively_checked"):
        assert results["Pank"][phase] == results["C"][phase]
    receipt = {"manifest": manifest, "shared_build_ms": build_times, "results": results}
    (root / "observed.json").write_text(json.dumps(receipt, indent=2) + "\n")
    verified = results["Pank"]["verified_with_complete_record"]
    retained = results["Pank"]["retained_results_without_call"]
    fallback = results["Pank"]["fallback_calls"]
    display = (
        "C / Pank — 12月 A12: 1 → 2セント。\n"
        "影響する保証: [first,12)（first=0〜11）の合計が各1セント増える。12件を再確認。\n"
        f"他月の単月照合11件を含めて再確認は各{verified}回。残り{retained}件は前の結果を引き継いだ。\n"
        f"12月とA12の対応が欠けた対照: 影響範囲は不明。各{fallback}件を再実行。依存記録の欠落は残る。\n"
    )
    (root / "delta.txt").write_text(display)
    print("Pank and C agree on all current and previous results.")
    for language, result in results.items():
        details = {key: value for key, value in result.items() if key not in ("before", "after", "selectively_checked")}
        print(language, json.dumps(details))


if __name__ == "__main__":
    main()
