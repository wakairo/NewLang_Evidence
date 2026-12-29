"""Measure the two ordinary CLI entry points on the fixed public corpora."""

import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from itertools import batched
import json
import os
from pathlib import Path
import re
import select
import signal
import subprocess
from tempfile import TemporaryDirectory, TemporaryFile
from time import monotonic


ROOT = Path(__file__).resolve().parent
PRLIMIT = "/usr/bin/prlimit"
GCC = "/usr/bin/gcc-14"
LIMITS = [PRLIMIT, "--as=4294967296", "--cpu=150", "--"]
DIAGNOSTIC = re.compile(r"\b(error|warning|note)(?:\([^)]*\))?\[([A-Z0-9-]+)\]", re.I)
LOCATION = re.compile(r":(\d+):\d+(?:-[\d:]+)?\s*:\s*$")
RESOURCE = re.compile(r"LIMIT|MEMORY|CAPACITY")
MAIN = re.compile(rb"\bfn\s+main\s*\(")
EXPORT = re.compile(rb"\bexport\s*\(\s*c\s*\)")
EXTERN = re.compile(rb"\bextern\s*\(\s*c\s*\)")
EXPECTED_REJECT = {"limits/continue", "limits/writes", "bad/r18", "bad/r19", "bad/r20"}


def execute(command, directory, wall_limit=180, record_rusage=False):
    with TemporaryFile(dir=directory) as log:
        start = monotonic()
        process = subprocess.Popen([*LIMITS, *map(str, command)], cwd=directory,
                                   stdout=log, stderr=log, start_new_session=True)
        fd = os.pidfd_open(process.pid)
        try:
            ready, _, _ = select.select([fd], [], [], wall_limit)
            if not ready:
                try:
                    os.killpg(process.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
            _, status, usage = os.wait4(process.pid, 0)
        finally:
            os.close(fd)
        elapsed = monotonic() - start
        process.returncode = os.waitstatus_to_exitcode(status)
        log.seek(0)
        output = log.read().decode("utf-8", "replace")

    diagnostics = []
    for line in output.splitlines():
        match = DIAGNOSTIC.search(line)
        if match:
            location = LOCATION.search(line[:match.start()])
            diagnostics.append({"kind": match[1].lower(), "code": match[2],
                                "line": int(location[1]) if location else None})
    first = diagnostics[0] if diagnostics else None
    first_error = next((entry for entry in diagnostics if entry["kind"] == "error"), None)
    rc = process.returncode
    if not ready:
        outcome = "timeout"
    elif rc < 0:
        outcome = "signal"
    elif rc == 0:
        outcome = "accept"
    elif not first_error or "INTERNAL" in first_error["code"]:
        outcome = "abnormal"
    elif RESOURCE.search(first_error["code"]):
        outcome = "resource"
    else:
        outcome = "reject"
    result = {"outcome": outcome, "rc": rc, "wall_s": round(elapsed, 6),
              "cpu_s": round(usage.ru_utime + usage.ru_stime, 6),
              "peak_rss_kib": usage.ru_maxrss, "first_diagnostic": first,
              "first_error": first_error}
    if record_rusage:
        result["rusage"] = {"user_s": usage.ru_utime, "system_s": usage.ru_stime,
                            "major_faults": usage.ru_majflt, "minor_faults": usage.ru_minflt,
                            "voluntary_context_switches": usage.ru_nvcsw,
                            "involuntary_context_switches": usage.ru_nivcsw}
    return result, output


def r40_rows():
    archive = ROOT / "r21"
    items = json.loads((archive / "expected.json").read_text())
    for name, oracle in items.items():
        yield f"r21/{oracle['kind']}", name, archive / oracle["file"], oracle


def public_rows(only_editing=False, exclude_editing=False):
    if only_editing:
        categories = ("editing",)
    elif exclude_editing:
        categories = ("good", "bad", "limits")
    else:
        categories = ("good", "bad", "editing", "limits")
    for category in categories:
        folder = ROOT / "public-sets" / category
        for row in (folder / "LIST.tsv").read_text().splitlines():
            group, name, start, end, digest = row.split("\t")
            label = f"{category}/{group}"
            oracle = {"kind": category, "lines": [int(start), int(end)], "sha256": digest}
            if label in EXPECTED_REJECT and int(start):
                oracle["kind"] = "bad"
            yield label, name, folder / group / (name + ".nl"), oracle
    if only_editing:
        return
    folder = ROOT / "public-corpus"
    for row in (folder / "LIST.tsv").read_text().splitlines():
        group, name, digest, _ = row.split("\t")
        yield f"fixed/{group}", name, folder / group / (name + ".nl"), {"kind": "fixed", "sha256": digest}


def native_control(directory, oracle):
    binary = directory / "program"
    options = ["-Wl,--wrap=malloc,--wrap=calloc,--wrap=realloc,--wrap=aligned_alloc,--wrap=free"]
    build, _ = execute([GCC, "-std=c17", "-pedantic-errors", "-O2", directory / "out.c",
                        *options, ROOT / "r21/tools/count_alloc.c", "-o", binary], directory)
    result = {"build": build, "oracle_match": False}
    if build["rc"] == 0:
        native, output = execute([binary], directory, wall_limit=30)
        counts = re.search(r"ALLOC=(\d+) FREE=(\d+)", output)
        alloc, free = (int(counts[1]), int(counts[2])) if counts else (None, None)
        result.update(run=native, alloc=alloc, free=free,
                      oracle_match=native["rc"] == 0 and alloc == oracle["alloc"] and free == oracle["free"])
    return result


def emit_arguments(directory, lib, ext):
    if not (lib or ext):
        return ["--emit-c17-to", "out.c"]

    args = ["--emit-c-library", "lib"]
    if ext:
        (directory / "e.h").touch()
        args.extend(["--c-header", "e.h"])
    return args


def measure(compiler, row, output_dir, native):
    group, name, source, oracle = row
    data = source.read_bytes()
    digest = sha256(data).hexdigest()
    if "sha256" in oracle and digest != oracle["sha256"]:
        raise ValueError(f"Input digest differs: {group}/{name}")
    lib, ext, main = bool(EXPORT.search(data)), bool(EXTERN.search(data)), bool(MAIN.search(data))
    with TemporaryDirectory(dir=output_dir) as temp:
        directory = Path(temp)
        check, _ = execute([compiler, "--check", source], directory)
        args = emit_arguments(directory, lib, ext)
        emit, _ = execute([compiler, *args, source], directory)
        emit["c_present"] = any(directory.glob("*.c"))
        result = {"group": group, "name": name, "sha256": digest, "oracle": oracle,
                  "declared_main": main, "declared_export": lib, "declared_extern": ext,
                  "check": check, "emit": emit}
        if (native and oracle["kind"] in {"good", "changed"} and check["rc"] == 0
                and emit["rc"] == 0 and (directory / "out.c").is_file()):
            result["native"] = native_control(directory, oracle)
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("compiler", type=Path)
    parser.add_argument("dataset", choices=("r40", "editing", "public", "public-without-editing"))
    parser.add_argument("output", type=Path)
    parser.add_argument("--jobs", type=int, default=1)
    parser.add_argument("--native", action="store_true")
    args = parser.parse_args()
    if args.jobs < 1 or (args.native and args.dataset != "r40"):
        parser.error("native controls apply to R40; jobs must be positive")
    compiler = args.compiler.resolve(strict=True)
    output = args.output.resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    rows = r40_rows() if args.dataset == "r40" else public_rows(
        only_editing=args.dataset == "editing", exclude_editing=args.dataset == "public-without-editing")
    counts = Counter()
    total = 0
    with output.open("x") as stream, ThreadPoolExecutor(args.jobs) as pool:
        for batch in batched(rows, 120):
            for result in pool.map(lambda row: measure(compiler, row, output.parent, args.native), batch):
                stream.write(json.dumps(result, ensure_ascii=False) + "\n")
                total += 1
                key = (result["group"].split("/")[0], result["check"]["outcome"], result["emit"]["outcome"])
                counts[key] += 1
            stream.flush()
            print(f"{args.dataset}: {total} rows", flush=True)
    for (group, check, emit), count in sorted(counts.items()):
        print(group, check, emit, count, sep="\t")


if __name__ == "__main__":
    main()
