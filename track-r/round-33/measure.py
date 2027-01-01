import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tarfile

ROOT = Path(__file__).resolve().parent
SENTINEL = b"R33 pre-existing destination\n"
WRAPPED = ("malloc", "calloc", "aligned_alloc", "posix_memalign", "free")
MODES = {
    "native": [],
    "asan": ["-fsanitize=address", "-fno-omit-frame-pointer"],
    "ubsan": ["-fsanitize=undefined", "-fno-sanitize-recover=all", "-fno-omit-frame-pointer"],
}
ENV = os.environ | {
    "ASAN_OPTIONS": "detect_leaks=1:halt_on_error=1",
    "UBSAN_OPTIONS": "halt_on_error=1:print_stacktrace=1",
    "LC_ALL": "C",
}

def invoke(command, logs, name, *, timeout=45):
    command = [str(part) for part in command]
    try:
        completed = subprocess.run(command, cwd=logs, env=ENV, capture_output=True, timeout=timeout)
        status, stdout, stderr = completed.returncode, completed.stdout, completed.stderr
    except subprocess.TimeoutExpired as error:
        status, stdout, stderr = "timeout", error.stdout or b"", error.stderr or b""
    except OSError as error:
        status, stdout, stderr = "launch-error", b"", str(error).encode()
    (logs / (name + ".stdout")).write_bytes(stdout)
    (logs / (name + ".stderr")).write_bytes(stderr)
    return {"argv": command, "status": status}

def positive_execution(entry, logs, generated):
    out = {}
    for mode, sanitizer_flags in MODES.items():
        executable = logs / mode
        compile_command = [
            "gcc", "-std=c17", "-O0", "-g", "-fno-builtin", "-fno-pie", "-no-pie",
            *sanitizer_flags, ROOT / "observer.c", generated,
            *(f"-Wl,--wrap={symbol}" for symbol in WRAPPED), "-o", executable,
        ]
        build = invoke(compile_command, logs, f"{mode}-build")
        results = []
        out[mode] = {"build": build, "runs": results}
        if build["status"] != 0:
            continue
        for number, expected in enumerate(entry["runs"]):
            tag = f"{mode}-{number:02d}"
            args = [int(expected["choose_left"]), int(expected["other_left"]), expected["fail_at"]]
            ran = invoke([executable, *args], logs, tag, timeout=10)
            output = (logs / (tag + ".stdout")).read_bytes()
            stderr = (logs / (tag + ".stderr")).read_bytes()
            expected_output = (
                f"value {expected['value']}\n" +
                "".join(f"{event} {index}\n" for event, index in expected["events"])
            )
            ran["passes"] = ran["status"] == 0 and output == expected_output.encode() and not stderr
            ran["expected"] = expected
            results.append(ran)
    return out

def run_case(entry, compiler, inputs, stage, check_command, emit_command):
    case = Path(entry["file"]).stem
    negative = case.startswith("N")
    logs = stage / case
    logs.mkdir()
    source = inputs / entry["file"]
    generated = logs / "output.c"
    check_args = [part.format(source=source) for part in check_command]
    header = logs / "output.h"
    emit_args = [part.format(source=source, output=generated,
                            output_base=generated.with_suffix("")) for part in emit_command]
    if negative:
        generated.write_bytes(SENTINEL)
        header.write_bytes(SENTINEL + b"header\n")
    check = invoke([compiler, *check_args], logs, "check")
    emit = invoke([compiler, *emit_args], logs, "emit")
    record = {"case": case, "check": check, "emit": emit}
    if negative:
        record["expected_reason"] = entry["category"]
        record["sentinel_preserved"] = generated.is_file() and generated.read_bytes() == SENTINEL
        record["header_sentinel_preserved"] = header.is_file() and header.read_bytes() == SENTINEL + b"header\n"
        for mode in ("check", "emit"):
            log = logs / f"{mode}.stderr"
            diagnostic = log.read_text(encoding="utf-8", errors="replace")
            if not diagnostic.strip():
                diagnostic = (logs / f"{mode}.stdout").read_text(encoding="utf-8", errors="replace")
            record[f"{mode}_diagnostic"] = diagnostic
    elif emit["status"] == 0 and generated.is_file():
        record["execution"] = positive_execution(entry, logs, generated)
    return record

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("compiler", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--archive", type=Path, default=ROOT / "track-r33-v1.tar")
    parser.add_argument("--jobs", type=int, default=4)
    parser.add_argument("--check-args", default='["--check", "{source}"]')
    parser.add_argument("--emit-args", default='["--emit-c-library", "{output_base}", "{source}"]')
    args = parser.parse_args()
    output = args.output.resolve()
    output.mkdir(parents=True)
    archive = args.archive.resolve()
    actual_hash = hashlib.sha256(archive.read_bytes()).hexdigest()
    recorded = {}
    for line in (ROOT / "SHA256SUMS").read_text().splitlines():
        digest, filename = line.split()
        recorded[filename] = digest
    expected_hash = recorded[archive.name]
    if actual_hash != expected_hash:
        raise ValueError("archive hash differs from the precommitted hash")
    inputs = output / "inputs"
    with tarfile.open(archive) as tar:
        tar.extractall(inputs, filter="data")
    oracle = json.loads((inputs / "oracle.json").read_text())
    compiler = args.compiler.resolve(strict=True)
    stage = output / "cases"
    stage.mkdir()
    entries = oracle["positives"] + oracle["negatives"]
    check_command = json.loads(args.check_args)
    emit_command = json.loads(args.emit_args)
    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        futures = [pool.submit(run_case, entry, compiler, inputs, stage, check_command, emit_command)
                   for entry in entries]
        results = [future.result() for future in futures]
    (output / "results.json").write_text(
        json.dumps({"archive_sha256": actual_hash, "results": results}, ensure_ascii=False, indent=2) + "\n")
    print(f"Recorded {len(results)} cases in {output.name}")

if __name__ == "__main__":
    main()
