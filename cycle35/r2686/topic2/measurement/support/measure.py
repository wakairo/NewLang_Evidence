import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import tarfile


ROOT = Path(__file__).resolve().parents[2]
MODES = {"native": [], "asan": ["-fsanitize=address"], "ubsan": ["-fsanitize=undefined"]}
ENV = {
    **os.environ,
    "LC_ALL": "C",
    "ASAN_OPTIONS": "detect_leaks=1:abort_on_error=1",
    "UBSAN_OPTIONS": "halt_on_error=1:print_stacktrace=1",
}


def invoke(args, cwd, log):
    args = [str(arg) for arg in args]
    (cwd / f"{log}.argv.json").write_text(json.dumps(args) + "\n")
    with (cwd / f"{log}.stdout").open("wb") as stdout, (cwd / f"{log}.stderr").open("wb") as stderr:
        try:
            completed = subprocess.run(args, cwd=cwd, stdin=subprocess.DEVNULL, stdout=stdout,
                                       stderr=stderr, env=ENV, timeout=45, check=False)
        except subprocess.TimeoutExpired:
            return {"status": "timeout", "exit": None}
    return {"status": "ok" if completed.returncode == 0 else "failed", "exit": completed.returncode}


def run_case(case, form, compiler, gcc, base):
    name = f"{case['identifier']}-{form}"
    work = base / name
    work.mkdir()
    source = ROOT / "originals" / f"{name}.nl"
    check = invoke([compiler, "--check", source], work, "check")
    emit = invoke([compiler, "--emit-c-library", "probe", source], work, "emit")
    emitted = (work / "probe.c").is_file() and (work / "probe.h").is_file()
    row = {
        "case": case["identifier"],
        "form": form,
        "expected": case["expected"],
        "expected_diagnostic": case.get("expected_diagnostic"),
        "check": check,
        "emit_c": {**emit, "generated": emitted},
        "native": {},
    }
    if case["expected"] != "accept":
        return row
    if check["status"] != "ok" or emit["status"] != "ok" or not emitted:
        return row
    for mode, mode_flags in MODES.items():
        executable = work / f"probe-{mode}"
        native = {"runs": []}
        row["native"][mode] = native
        native["build"] = invoke([
            gcc, "-std=c17", "-O1", "-g", "-fno-omit-frame-pointer", "-fno-builtin",
            "-fno-pie", "-no-pie", "-fno-sanitize-recover=all", *mode_flags,
            "-I.", "probe.c", ROOT / "measurement/support/observer.c",
            "-Wl,--wrap=malloc,--wrap=calloc,--wrap=aligned_alloc,--wrap=posix_memalign,--wrap=free",
            "-o", executable,
        ], work, f"link-{mode}")
        if native["build"]["status"] != "ok":
            continue
        for expected in case["outcomes"]:
            flag = int(expected["flag"])
            fail_at = expected["fail_at"]
            log = f"run-{mode}-flag{flag}-oom{fail_at}"
            run = invoke([executable, flag, fail_at], work, log)
            stdout = (work / f"{log}.stdout").read_bytes()
            try:
                actual = json.loads(stdout)
            except (UnicodeDecodeError, json.JSONDecodeError):
                actual = None
            expected_trace = {
                key: expected[key] for key in ("value", "allocation_attempts", "free")
            } | {"live": 0, "invalid_releases": 0, "overflow": False}
            stderr_empty = (work / f"{log}.stderr").stat().st_size == 0
            native["runs"].append({
                **run, "flag": expected["flag"], "fail_at": fail_at,
                "actual": actual, "expected": expected_trace, "stderr_empty": stderr_empty,
                "matches_oracle": actual == expected_trace and run["status"] == "ok" and stderr_empty,
            })
    return row


def match_mode(a, b, mode):
    left, right = a["native"].get(mode), b["native"].get(mode)
    if left is None or right is None:
        return None
    if left["build"]["status"] != "ok" or right["build"]["status"] != "ok":
        return None
    return all(
        (x["actual"], x["status"], x["stderr_empty"]) == (y["actual"], y["status"], y["stderr_empty"])
        for x, y in zip(left["runs"], right["runs"], strict=True)
    )


def pass_mode(row, mode):
    result = row["native"].get(mode)
    return bool(result and result["build"]["status"] == "ok" and result["runs"]
                and all(run["matches_oracle"] for run in result["runs"]))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--compiler", type=Path, required=True)
    parser.add_argument("--checkout", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--sha", required=True)
    options = parser.parse_args()
    compiler = options.compiler.resolve()
    checkout = options.checkout.resolve()
    output = options.output.resolve()
    gcc = shutil.which("gcc-14")
    assert gcc is not None
    observed_sha = subprocess.check_output(["git", "-C", checkout, "rev-parse", "HEAD"], text=True).strip()
    assert observed_sha == options.sha
    archive_path = ROOT / "originals.tar"
    with archive_path.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    assert digest == (ROOT / "originals.sha256").read_text().split()[0]
    with tarfile.open(archive_path) as archive:
        for entry in archive.getmembers():
            with archive.extractfile(entry) as saved:
                assert saved.read() == (ROOT / entry.name).read_bytes(), entry.name

    oracle = json.loads((ROOT / "originals/oracle.json").read_text())
    output.mkdir()
    versions = {
        "compiler": subprocess.check_output([compiler, "--version"], text=True).strip(),
        "revision": observed_sha, "gcc": subprocess.check_output([gcc, "-dumpfullversion"], text=True).strip(),
        "originals_sha256": digest,
    }
    items = [(case, form, compiler, gcc, output) for case in oracle["cases"] for form in case["forms"]]
    with ThreadPoolExecutor(max_workers=4) as workers:
        rows = list(workers.map(lambda args: run_case(*args), items))

    rejected_positives = []
    accepted_negatives = []
    for row in rows:
        actual_accept = row["check"]["status"] == "ok"
        actual_emit = row["emit_c"]["status"] == "ok" and row["emit_c"]["generated"]
        name = f"{row['case']}-{row['form']}"
        if row["expected"] == "accept" and (not actual_accept or not actual_emit):
            rejected_positives.append(name)
        if row["expected"] == "reject" and (actual_accept or actual_emit):
            accepted_negatives.append(name)

    forms = {(row["case"], row["form"]): row for row in rows}
    pairs = []
    for case in oracle["cases"]:
        if len(case["forms"]) == 1:
            continue
        a, b = [forms[case["identifier"], form] for form in case["forms"]]
        pairs.append({
            "case": a["case"], "expected": a["expected"],
            "paired_check": a["check"]["status"] == b["check"]["status"],
            "paired_emit_c": (a["emit_c"]["status"], a["emit_c"]["generated"])
                             == (b["emit_c"]["status"], b["emit_c"]["generated"]),
            "paired_runs": {mode: match_mode(a, b, mode) for mode in MODES},
            "both_match_oracle": {mode: pass_mode(a, mode) and pass_mode(b, mode) for mode in MODES},
        })
    (output / "result.json").write_text(json.dumps({
        "versions": versions, "rows": rows, "pairs": pairs,
        "unexpected_positive_rejections": rejected_positives,
        "unexpected_negative_acceptances": accepted_negatives,
    }, ensure_ascii=False, indent=2) + "\n")
    if accepted_negatives:
        print(f"Accepted negative programs: {len(accepted_negatives)}")
    print("Measurement logs saved.")


if __name__ == "__main__":
    main()
