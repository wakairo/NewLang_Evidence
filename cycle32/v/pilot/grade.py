"""Keyless machine checks. Production grading runs the candidate in an OCI worker."""
from __future__ import annotations

import argparse
import base64
import csv
from dataclasses import asdict, dataclass
import io
import json
import os
from pathlib import Path
import re
import resource
import select
import shlex
import signal
import subprocess
import tempfile
import time
from typing import Any
from uuid import uuid4

BASE = Path(__file__).resolve().parent
UINT64_MAX = (1 << 64) - 1
MAX_OPERATIONS = 16384
OUTPUT_LIMIT = 16 * 1024 * 1024
FORMAT = re.compile(r"(?:0|[1-9][0-9]{0,19})(?: (?:0|[1-9][0-9]{0,19})){3}\n")
CASE_NAME = re.compile(r"[a-zA-Z0-9_.-]{1,80}")
CFLAGS = [
    "-std=c17", "-Wall", "-Wextra", "-Wpedantic", "-Werror",
    "-fno-builtin-malloc", "-fno-builtin-calloc", "-fno-builtin-realloc", "-fno-builtin-free",
]
WRAP = "-Wl,--wrap=malloc,--wrap=calloc,--wrap=realloc,--wrap=free"
BUILD_MODES = {
    "normal": ["-O2"],
    "sanitized": ["-O1", "-fsanitize=address,undefined", "-fno-sanitize-recover=all",
                  "-fno-omit-frame-pointer", "-no-pie"],
}
ABI_HEADER = """#ifndef PILOT_ABI_H
#define PILOT_ABI_H
#include <stdint.h>
void pilot_main(void);
uint64_t pilot_get(uint64_t index);
void pilot_control(uint64_t op_index);
void pilot_out(uint64_t kind, uint64_t a, uint64_t b, uint64_t c);
void pilot_alloc_role(uint64_t role);
uint64_t pilot_storage_len(void);
uint64_t pilot_storage_read(uint64_t index);
uint64_t pilot_storage_write(uint64_t index, uint64_t byte);
uint64_t pilot_storage_commit(uint64_t index, uint64_t marker);
uint64_t pilot_storage_truncate(uint64_t end);
#endif
"""
CASE_WORKER = r"""
import base64
import json
import os
from pathlib import Path
import resource
import signal
import subprocess
import sys
import tempfile
import time

MAX_OUTPUT = 16 * 1024 * 1024


def limit_files():
    resource.setrlimit(resource.RLIMIT_FSIZE, (MAX_OUTPUT, MAX_OUTPUT))


def run(request):
    started = time.monotonic()
    timeout = False
    unavailable = None
    code = None
    with tempfile.TemporaryDirectory(prefix="pilot-case-") as directory:
        cwd = Path(directory)
        env = {
            "PATH": "/usr/bin:/bin", "HOME": directory, "TZ": "UTC", "LC_ALL": "C",
            "ASAN_OPTIONS": "detect_leaks=1:halt_on_error=1",
            "UBSAN_OPTIONS": "halt_on_error=1:print_stacktrace=1",
        }
        with tempfile.TemporaryFile() as out, tempfile.TemporaryFile() as err:
            try:
                binary = "/pilot-" + request["mode"]
                with subprocess.Popen(
                    [binary], cwd=cwd, env=env, stdin=subprocess.PIPE, stdout=out, stderr=err,
                    close_fds=True, start_new_session=True, preexec_fn=limit_files,
                ) as child:
                    try:
                        child.communicate(base64.b64decode(request["input"]), timeout=request["timeout"])
                    except subprocess.TimeoutExpired:
                        timeout = True
                        try:
                            os.killpg(child.pid, signal.SIGKILL)
                        except ProcessLookupError:
                            pass
                        child.communicate()
                    code = child.returncode
            except OSError as exc:
                unavailable = exc.strerror
                err.write(str(exc).encode())
            out.seek(0)
            err.seek(0)
            return {
                "code": code, "timeout": timeout, "unavailable": unavailable,
                "seconds": round(time.monotonic() - started, 6),
                "stdout": base64.b64encode(out.read(MAX_OUTPUT)).decode("ascii"),
                "stderr": base64.b64encode(err.read(MAX_OUTPUT)).decode("ascii"),
            }


print(json.dumps({"ready": True}), flush=True)
for line in sys.stdin.buffer:
    print(json.dumps(run(json.loads(line))), flush=True)
"""


def limit_files() -> None:
    resource.setrlimit(resource.RLIMIT_FSIZE, (OUTPUT_LIMIT, OUTPUT_LIMIT))


@dataclass
class Process:
    code: int | None
    timeout: bool
    seconds: float
    stdout: str
    stderr: str
    unavailable: str | None = None

    def ok(self) -> bool:
        return self.code == 0 and not self.timeout and self.unavailable is None


def invoke(command: list[str], directory: Path, log: Path, timeout: float,
           env: dict[str, str], supplied: bytes | None = None,
           isolated_container: str | None = None) -> Process:
    stdout = log.with_suffix(".stdout")
    stderr = log.with_suffix(".stderr")
    started = time.monotonic()
    completed = Process(None, False, 0, stdout.name, stderr.name)
    with stdout.open("wb") as out, stderr.open("wb") as err:
        try:
            with subprocess.Popen(
                command, cwd=directory, env=env,
                stdin=subprocess.PIPE if supplied is not None else subprocess.DEVNULL,
                stdout=out, stderr=err, close_fds=True, start_new_session=True,
                preexec_fn=limit_files,
            ) as child:
                try:
                    child.communicate(supplied, timeout=timeout)
                except subprocess.TimeoutExpired:
                    completed.timeout = True
                    try:
                        os.killpg(child.pid, signal.SIGKILL)
                    except ProcessLookupError:
                        pass
                    child.communicate()
                completed.code = child.returncode
        except OSError as exc:
            completed.unavailable = exc.strerror
            err.write(f"{exc}\n".encode())
    if isolated_container and completed.code in (125, 126, 127):
        completed.unavailable = f"container or tool unavailable (exit {completed.code})"
    if isolated_container and (completed.timeout or completed.unavailable):
        try:
            subprocess.run(["docker", "rm", "--force", isolated_container],
                           env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                           timeout=6, check=False)
        except (OSError, subprocess.TimeoutExpired):
            pass
    completed.seconds = round(time.monotonic() - started, 6)
    return completed


def bind(source: Path, target: str, readonly: bool = True) -> str:
    fields = ["type=bind", f"source={source}", f"target={target}"]
    if readonly:
        fields.append("readonly")
    stream = io.StringIO()
    csv.writer(stream, lineterminator="").writerow(fields)
    return stream.getvalue()


class Worker:
    def __init__(self, image: str | None, build: Path, candidate: Path) -> None:
        self.image = image
        self.build = build
        self.candidate = candidate
        self.env = {
            "PATH": os.environ.get("PATH", os.defpath), "HOME": str(build),
            "LANG": "C", "LC_ALL": "C", "TZ": "UTC",
            "ASAN_OPTIONS": "detect_leaks=1:halt_on_error=1",
            "UBSAN_OPTIONS": "halt_on_error=1:print_stacktrace=1",
        }
        if image:
            # Docker's configuration stays on the host. It is never passed to a worker.
            for name in ("HOME", "DOCKER_CONFIG", "DOCKER_HOST", "XDG_RUNTIME_DIR"):
                if name in os.environ:
                    self.env[name] = os.environ[name]

    def docker(self, worker_name: str, *extra: str) -> list[str]:
        return [
            "docker", "run", "--rm", "--pull", "never", "--name", worker_name, "--network", "none",
            "--cap-drop", "ALL", "--security-opt", "no-new-privileges",
            "--user", f"{os.getuid()}:{os.getgid()}",
            "--pids-limit", "64", "--memory", "2g", "--cpus", "2",
            "--read-only", "--tmpfs", "/tmp:rw,nosuid,nodev,size=256m",
            "--env", "HOME=/tmp", "--env", "LC_ALL=C", "--env", "TZ=UTC",
            *extra,
        ]

    def tool(self, command: list[str], log: Path, timeout: float) -> Process:
        if not self.image:
            return invoke(command, self.build, log, timeout, self.env)
        name = f"pank-pilot-build-{uuid4().hex}"
        args = self.docker(
            name, "--workdir", "/build",
            "--mount", bind(self.build, "/build", readonly=False),
            "--mount", bind(self.candidate.parent, "/candidate"),
            "--mount", bind(BASE / "driver.c", "/driver.c"),
            "--entrypoint", "/bin/sh",
        )
        args += [self.image, "-ec", shlex.join(command)]
        return invoke(args, self.build, log, timeout, self.env, isolated_container=name)

    def executable(self, binary: Path, log: Path, supplied: bytes, timeout: float) -> Process:
        return invoke([str(binary)], self.build, log, timeout, self.env, supplied)


class CaseWorker:
    """Keep one keyless container. Do not send the next case before this one exits."""

    def __init__(self, worker: Worker, binaries: dict[str, Path], stderr: Path) -> None:
        self.worker = worker
        self.binaries = binaries
        self.stderr = stderr
        self.buffer = bytearray()
        self.name = f"pank-pilot-cases-{uuid4().hex}"
        self.process: subprocess.Popen | None = None
        self.error: str | None = None
        self.raw_error = None

    def __enter__(self) -> CaseWorker:
        if not self.worker.image or not self.binaries:
            return self
        command = self.worker.docker(self.name, "--interactive", "--workdir", "/tmp")
        for mode, binary in self.binaries.items():
            command.extend(["--mount", bind(binary, f"/pilot-{mode}")])
        command += ["--entrypoint", "/usr/bin/python3", self.worker.image, "-u", "-c", CASE_WORKER]
        self.raw_error = self.stderr.open("wb")
        try:
            self.process = subprocess.Popen(
                command, cwd=self.worker.build, env=self.worker.env, stdin=subprocess.PIPE,
                stdout=subprocess.PIPE, stderr=self.raw_error, close_fds=True,
                start_new_session=True, preexec_fn=limit_files,
            )
            if self.read_response(30) != {"ready": True}:
                raise ValueError("OCI worker did not report readiness")
        except (OSError, ValueError, TimeoutError) as exc:
            self.error = str(exc)
            self.stop()
        return self

    def read_response(self, timeout: float) -> dict[str, Any]:
        assert self.process is not None and self.process.stdout is not None
        deadline = time.monotonic() + timeout
        fd = self.process.stdout.fileno()
        while b"\n" not in self.buffer:
            left = deadline - time.monotonic()
            if left <= 0 or not select.select([fd], [], [], left)[0]:
                raise TimeoutError("OCI worker did not return a complete response")
            data = os.read(fd, 65536)
            if not data:
                raise ValueError("OCI worker exited without a response")
            self.buffer.extend(data)
            if len(self.buffer) > OUTPUT_LIMIT * 3 + 4096:
                raise ValueError("OCI worker response exceeded the log limit")
        end = self.buffer.index(b"\n")
        response = json.loads(self.buffer[:end])
        del self.buffer[:end + 1]
        return response

    def stop(self) -> None:
        if self.process is None:
            return
        if self.process.stdin is not None:
            try:
                self.process.stdin.close()
            except BrokenPipeError:
                pass
        try:
            self.process.wait(timeout=4)
        except subprocess.TimeoutExpired:
            try:
                subprocess.run(["docker", "rm", "--force", self.name],
                               env=self.worker.env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                               timeout=6, check=False)
            except (OSError, subprocess.TimeoutExpired):
                pass
            if self.process.poll() is None:
                try:
                    os.killpg(self.process.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                self.process.wait()
        if self.process.stdout is not None:
            self.process.stdout.close()
        self.process = None

    def __exit__(self, *_args: Any) -> None:
        self.stop()
        if self.raw_error is not None:
            self.raw_error.close()

    def executable(self, mode: str, log: Path, supplied: bytes, timeout: float) -> Process:
        if not self.worker.image:
            return self.worker.executable(self.binaries[mode], log, supplied, timeout)
        started = time.monotonic()
        stdout = log.with_suffix(".stdout")
        stderr = log.with_suffix(".stderr")
        if self.process is not None and self.process.stdin is not None:
            request = {"mode": mode, "input": base64.b64encode(supplied).decode("ascii"),
                       "timeout": timeout}
            try:
                self.process.stdin.write((json.dumps(request) + "\n").encode("ascii"))
                self.process.stdin.flush()
                response = self.read_response(timeout + 12)
                stdout.write_bytes(base64.b64decode(response["stdout"], validate=True))
                stderr.write_bytes(base64.b64decode(response["stderr"], validate=True))
                return Process(response["code"], response["timeout"], response["seconds"],
                               stdout.name, stderr.name, response["unavailable"])
            except (OSError, ValueError, TimeoutError, KeyError) as exc:
                self.error = str(exc)
                self.stop()
        stdout.write_bytes(b"")
        stderr.write_text((self.error or "OCI case worker unavailable") + "\n", encoding="utf-8")
        return Process(None, False, round(time.monotonic() - started, 6), stdout.name,
                       stderr.name, self.error or "OCI case worker unavailable")


def uint64(value: Any) -> bool:
    return type(value) is int and 0 <= value <= UINT64_MAX


def load_cases(phase: int, seed_file: Path) -> list[dict[str, Any]]:
    # Only the grading host imports the oracle and reads the seed.
    from oracle import suite

    seed = int(seed_file.read_text(encoding="ascii").strip(), 10)
    if seed < 0:
        raise ValueError("the seed must be nonnegative")
    cases = suite(phase, seed)
    if not isinstance(cases, list) or not cases:
        raise ValueError("oracle must return a nonempty list of checks")
    seen = set()
    for case in cases:
        name = case["id"]
        if (not isinstance(name, str) or not CASE_NAME.fullmatch(name)
                or name in {".", ".."} or name in seen):
            raise ValueError(f"invalid or duplicate check ID: {name!r}")
        needs = case.get("needs", [])
        if not isinstance(needs, list) or not all(n in seen for n in needs):
            raise ValueError(f"check {name} depends on an unavailable prior ID")
        words = case["words"]
        if (not isinstance(words, list) or not words or not all(map(uint64, words))
                or words[0] > MAX_OPERATIONS or len(words) != 1 + words[0] * 6):
            raise ValueError(f"check {name} has invalid operation words")
        expected = case["expect"]
        if not isinstance(expected, list) or not all(
            isinstance(row, (tuple, list)) and len(row) == 4 and all(map(uint64, row))
            for row in expected
        ):
            raise ValueError(f"check {name} has invalid expected output")
        seen.add(name)
    return cases


def build(worker: Worker, language: str, tools: argparse.Namespace,
          log: Path) -> tuple[dict[str, Process], dict[str, Path]]:
    steps: dict[str, Process] = {}
    binaries: dict[str, Path] = {}
    staged = worker.build
    if worker.image:
        source_path = f"/candidate/{worker.candidate.name}"
        build_path = "/build"
        driver_path = "/driver.c"
    else:
        source_path = str(worker.candidate)
        build_path = str(staged)
        driver_path = str(BASE / "driver.c")
    header = f"{build_path}/pilot_abi.h"
    (staged / "pilot_abi.h").write_text(ABI_HEADER, encoding="ascii")
    if language == "pank":
        c_library = f"{build_path}/pilot_candidate"
        for label, args in {
            "pank-check": ["--check", source_path],
            "pank-emit": ["--emit-c-library", c_library, source_path, "--c-header", header],
        }.items():
            steps[label] = worker.tool([tools.pank_compiler, "--contracts=check", *args],
                                       log / label, tools.build_timeout)
        if not all(step.ok() for step in steps.values()):
            return steps, binaries
        candidate_inputs = [f"{c_library}.c"]
        shim = staged / "pilot_candidate_extern.c"
        if shim.is_file() and shim.stat().st_size:
            candidate_inputs.append(f"{c_library}_extern.c")
    else:
        candidate_inputs = [source_path]

    for configuration, compiler_args in BUILD_MODES.items():
        binary = staged / f"pilot-{configuration}"
        command = [
            tools.cc, *CFLAGS, *compiler_args, "-I", build_path,
            *candidate_inputs, driver_path, WRAP, "-o", f"{build_path}/{binary.name}",
        ]
        steps[configuration] = worker.tool(command, log / configuration, tools.build_timeout)
        if steps[configuration].ok() and binary.is_file() and not binary.is_symlink():
            binaries[configuration] = binary.resolve()
    return steps, binaries


def output_rows(path: Path) -> list[list[int]]:
    with path.open("r", encoding="ascii", newline="") as stream:
        rows = []
        for number, line in enumerate(stream, 1):
            if not FORMAT.fullmatch(line):
                raise ValueError(f"invalid output record {number}")
            row = [int(word) for word in line.split(" ")]
            if not all(map(uint64, row)):
                raise ValueError(f"out-of-range output record {number}")
            rows.append(row)
    return rows


def observed_events(path: Path) -> tuple[dict[str, list[dict[str, Any]]], list[str]]:
    events: dict[str, list[dict[str, Any]]] = {"alloc": [], "storage": []}
    born: dict[int, tuple[int, int]] = {}
    violations: list[str] = []
    ended = False
    with path.open("r", encoding="utf-8", errors="replace") as stream:
        for line in stream:
            if not line.startswith("PILOT\t"):
                continue
            _, action, *fields = line.rstrip("\n").split("\t")
            if action == "alloc":
                method, *numbers = fields
                op, identity, role, count, size, replaced, success, fault = map(int, numbers)
                events["alloc"].append({
                    "action": "alloc", "op": op, "role": role, "id": identity, "method": method,
                    "count": count, "size": size, "success": bool(success), "fault": bool(fault),
                })
                if success:
                    born[identity] = (op, role)
                    if replaced:
                        previous_op, previous_role = born.pop(replaced)
                        events["alloc"].append({"action": "free", "method": "realloc", "op": op,
                                                "role": previous_role, "id": replaced,
                                                "new": previous_op == op})
            elif action == "free":
                op, identity, role = map(int, fields)
                previous_op, _ = born.pop(identity)
                events["alloc"].append({"action": "free", "method": "free", "op": op, "role": role,
                                        "id": identity, "new": previous_op == op})
            elif action == "live":
                identity, role = map(int, fields)
                op, _ = born[identity]
                events["alloc"].append({"action": "live", "op": op, "role": role, "id": identity})
            elif action == "storage":
                method, *numbers = fields
                op, index, value, result, fault = map(int, numbers)
                events["storage"].append({"action": method, "op": op, "index": index, "value": value,
                                          "result": result, "fault": bool(fault)})
            elif action == "violation":
                violations.append("\t".join(fields))
            elif action == "end":
                if ended:
                    violations.append("duplicate observer end")
                ended = True
            elif action not in {"fault", "control"}:
                violations.append("unknown observer event")
    if not ended:
        violations.append("observer ended without a result")
    return events, violations


def check_monitors(case: dict[str, Any], events: dict[str, list[dict[str, Any]]]) -> list[dict[str, Any]]:
    failures: list[dict[str, Any]] = []
    for source, observed in events.items():
        for rule_number, rule in enumerate(case.get(source, []), 1):
            lower = rule.get("min", 1)
            upper = rule.get("max", None)
            roles = rule.get("roles")
            condition = {key: value for key, value in rule.items() if key not in {"min", "max", "roles"}}
            count = sum(
                (roles is None or event.get("role") in roles)
                and all(key in event and event[key] == value for key, value in condition.items())
                for event in observed
            )
            if count < lower or (upper is not None and count > upper):
                failures.append({"source": source, "rule": rule_number, "observed_count": count})
    return failures


def grade_case(worker: CaseWorker, mode: str, case: dict[str, Any],
               log: Path, timeout: float) -> dict[str, Any]:
    supplied = (" ".join(map(str, case["words"])) + "\n").encode("ascii")
    process = worker.executable(mode, log, supplied, timeout)
    result: dict[str, Any] = {"process": asdict(process)}
    if not process.ok():
        result["status"] = ("observed_timeout" if process.timeout else
                            "environment_unavailable" if process.unavailable else "nonzero_exit")
        return result
    try:
        rows = output_rows(log.with_suffix(".stdout"))
        events, violations = observed_events(log.with_suffix(".stderr"))
    except (UnicodeError, ValueError, KeyError) as exc:
        return {**result, "status": "protocol_mismatch", "diagnostic": str(exc)}
    if violations:
        return {**result, "status": "protocol_mismatch", "diagnostics": violations}
    expected = [list(row) for row in case["expect"]]
    monitor_failures = check_monitors(case, events)
    result["rows"] = len(rows)
    result["expected_rows"] = len(expected)
    if rows != expected:
        result["first_different_row"] = next(
            (n for n, (observe, expect) in enumerate(zip(rows, expected), 1) if observe != expect),
            min(len(rows), len(expected)) + 1,
        )
    if monitor_failures:
        result["monitor_failures"] = monitor_failures
    result["status"] = "pass" if rows == expected and not monitor_failures else "direct_mismatch"
    return result


def grade(config: argparse.Namespace) -> None:
    cases = load_cases(config.phase, config.seed_file)
    if config.public_examples is not None:
        wanted = {case["id"] for case in json.loads(config.public_examples.read_text())}
        cases = [case | {"needs": [item for item in case["needs"] if item in wanted]}
                 for case in cases if case["id"] in wanted]
    output = config.output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    if any(output.iterdir()):
        raise ValueError("the output directory must be empty")
    raw_build = output / "build"
    raw_build.mkdir()
    raw_cases = output / "cases"
    raw_cases.mkdir()
    with tempfile.TemporaryDirectory(prefix="pank-pilot-build-") as temporary:
        candidate = config.candidate.resolve(strict=True)
        layout = Path(temporary)
        build_dir = layout / "build"
        input_dir = layout / "input"
        build_dir.mkdir()
        input_dir.mkdir()
        isolated_source = input_dir / candidate.name
        isolated_source.write_bytes(candidate.read_bytes())
        worker = Worker(config.image, build_dir, isolated_source)
        steps, binaries = build(worker, config.language, config, raw_build)
        results = []
        scored: dict[str, str] = {}
        with CaseWorker(worker, binaries, raw_cases / "oci-worker.stderr") as case_worker:
            for case in cases:
                name = case["id"]
                logs = raw_cases / name
                logs.mkdir()
                blocked = [group for group in case.get("needs", []) if scored[group] != "pass"]
                runs = {}
                for mode in BUILD_MODES:
                    if mode in binaries:
                        runs[mode] = grade_case(case_worker, mode, case,
                                                logs / mode, config.case_timeout)
                    else:
                        runs[mode] = {"status": "build_unavailable"}
                normal = runs["normal"]["status"]
                if "normal" not in binaries:
                    status = "build_unavailable"
                elif blocked:
                    status = "dependency_missing"
                else:
                    status = normal
                scored[name] = status
                results.append({"id": name, "needs": case.get("needs", []), "blocked_by": blocked,
                                "status": status, "runs": runs})

    unavailable = any(step.unavailable for step in steps.values()) or any(
        run["status"] == "environment_unavailable" for case in results for run in case["runs"].values())
    points = sum(x["status"] == "pass" for x in results)
    report = {
        "schema": "pank-pilot-machine-report-1",
        "language": config.language, "phase": config.phase,
        "isolated_worker": bool(config.image),
        "build": {name: asdict(step) for name, step in steps.items()},
        "normal_build_available": "normal" in binaries,
        "sanitized_build_available": "sanitized" in binaries,
        "grader_environment_unavailable": unavailable,
        "build_needs_independent_classification": len(binaries) != len(BUILD_MODES),
        "functional_points": points, "functional_total": len(cases),
        "g0_functional_checks_passed": points == len(cases),
        "sanitized_diagnostic_checks_passed": sum(x["runs"]["sanitized"]["status"] == "pass"
                                                for x in results),
        "checks": results,
    }
    (output / "report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("language", choices=("c", "pank"))
    parser.add_argument("phase", type=int, choices=(1, 2))
    parser.add_argument("candidate", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--seed-file", type=Path, required=True)
    parser.add_argument("--public-examples", type=Path)
    parser.add_argument("--image", help="OCI image for build and case workers; omitting it is for trusted local fixtures only")
    parser.add_argument("--cc", default=os.getenv("PILOT_CC", "gcc-14"))
    parser.add_argument("--pank-compiler", default=os.getenv("PILOT_NEWLANGC", "newlangc"))
    parser.add_argument("--build-timeout", type=float, default=60)
    parser.add_argument("--case-timeout", type=float, default=15)
    args = parser.parse_args()
    if args.case_timeout <= 0 or args.build_timeout <= 0:
        parser.error("worker timeouts must be positive")
    try:
        grade(args)
    except (OSError, ValueError) as exc:
        parser.exit(2, f"grader setup failed: {exc}\n")


if __name__ == "__main__":
    main()
