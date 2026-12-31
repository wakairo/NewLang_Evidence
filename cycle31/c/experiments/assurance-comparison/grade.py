"""Run the same keyless grading tools on one source artifact."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import time

HERE = Path(__file__).resolve().parent
C_FLAGS = ["-std=c17", "-Wall", "-Wextra", "-Werror"]
GENERATED_FLAGS = [
    "-Wno-unused-function", "-Wno-unused-variable", "-Wno-unused-parameter",
    "-Wno-unused-but-set-variable",
]
PROOF_FLAGS = [
    "--gcc", "--64", "--bounds-check", "--pointer-check", "--signed-overflow-check",
    "--unsigned-overflow-check", "--conversion-check", "--undefined-shift-check",
    "--div-by-zero-check", "--unwind", "17", "--unwinding-assertions", "--slice-formula",
    "--arrays-uf-never", "--stop-on-fail", "--trace",
]


def invoke(args, cwd, limit, input_data=None):
    started = time.monotonic()
    try:
        run = subprocess.run(args, cwd=cwd, capture_output=True, timeout=limit, input=input_data)
        status = run.returncode
        output = (run.stdout + run.stderr).decode("utf-8", errors="replace")
    except subprocess.TimeoutExpired as error:
        status = 124
        output = (error.stdout or b"").decode("utf-8", errors="replace")
    return {"status": status, "seconds": round(time.monotonic() - started, 4), "output": output}


def worker(args):
    compiler = ["newlangc", "--version"] if args.arm == "pank" else ["gcc-14", "-dumpfullversion"]
    result = dict.fromkeys(("compiled", "public_pass", "proof_pass", "safety_pass"), False)
    result.update(candidate_sha256=hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
                  partition="sealed" if args.sealed_from_stdin else "public", stages={})
    sealed_data = sys.stdin.buffer.read() if args.sealed_from_stdin else None
    with tempfile.TemporaryDirectory() as directory:
        cwd = Path(directory)

        def step(name, command, limit=30, input_data=None):
            outcome = invoke(command, cwd, limit, input_data)
            result["stages"][name] = outcome
            return outcome["status"] == 0

        step("compiler", compiler)
        unit = args.candidate
        if args.arm == "pank":
            if not step("pank-check", ["newlangc", "--check", unit]):
                return result
            if not step("pank-c17", ["newlangc", "--contracts=check", "--emit-c-library", "emitted", unit]):
                return result
            unit = cwd / "emitted.c"
            result["generated_sha256"] = hashlib.sha256(unit.read_bytes()).hexdigest()
        cflags = C_FLAGS + (GENERATED_FLAGS if args.arm == "pank" else [])
        revision = f"-DREVISION={args.revision}"
        native = [HERE / "native.c", unit]
        normal = step("strict-build", ["gcc-14", *cflags, revision, "-O2", *native, "-o", "strict"])
        sanitized = step("sanitizers-build", [
            "gcc-14", *cflags, revision, "-O1", "-g", "-no-pie", "-fno-omit-frame-pointer",
            "-fsanitize=address,undefined", *native, "-o", "sanitizers",
        ])
        result["compiled"] = normal and sanitized
        if not result["compiled"]:
            return result

        cases = ["python3", HERE / "cases.py", str(args.revision)]
        sealed = ["--sealed-from-stdin"] if args.sealed_from_stdin else []
        public_ok = step("strict-cases", [*cases, cwd / "strict", *sealed], input_data=sealed_data)
        sanitizer_ok = step("sanitizers-cases", [*cases, cwd / "sanitizers", *sealed], input_data=sealed_data)
        result["public_pass"] = public_ok
        result["safety_pass"] = sanitizer_ok
        if args.sealed_from_stdin:
            return result

        step("cbmc", ["cbmc", "--version"])
        parts = [
            step(f"proof-lengths-{valid}", [
                "cbmc", *PROOF_FLAGS, f"-DVALID_LENGTHS={valid}", revision, "-Dabort=proof_abort",
                HERE / "proof-harness.c", unit,
            ], limit=90)
            for valid in (0, 1)
        ]
        result["proof_pass"] = all(parts)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("arm", choices=("c", "pank"))
    parser.add_argument("revision", type=int, choices=(1, 2))
    parser.add_argument("candidate", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--image")
    parser.add_argument("--sealed", type=Path)
    parser.add_argument("--worker", action="store_true", help=argparse.SUPPRESS)
    parser.add_argument("--sealed-from-stdin", action="store_true", help=argparse.SUPPRESS)
    args = parser.parse_args()
    args.candidate = args.candidate.resolve()
    if args.worker:
        print(json.dumps(worker(args)))
        return
    if not args.image:
        parser.error("--image is required")
    args.out.mkdir(parents=True, exist_ok=False)
    leaf = "candidate.c" if args.arm == "c" else "candidate.nl"
    target = "/input/" + leaf
    cmd = [
        "docker", "run", "--rm", "--platform", "linux/amd64", "--network", "none",
        "--read-only", "--cap-drop", "ALL", "--security-opt", "no-new-privileges",
        "--user", "65534:65534", "--pids-limit", "128", "--memory", "1536m", "--cpus", "2",
        "--tmpfs", "/tmp:rw,exec,nosuid,nodev,size=256m", "-e", "HOME=/tmp", "-e",
        "ASAN_OPTIONS=detect_leaks=1:halt_on_error=1", "-e", "UBSAN_OPTIONS=halt_on_error=1",
        "--mount", f"type=bind,src={args.candidate},dst={target},readonly",
    ]
    with tempfile.TemporaryDirectory() as staging:
        staged = Path(staging) / leaf
        staged.write_bytes(args.candidate.read_bytes())
        staged.chmod(0o444)
        cmd[-1] = f"type=bind,src={staged},dst={target},readonly"
        cmd += [args.image, "python3", "/opt/grader/grade.py", args.arm,
                str(args.revision), target, "/tmp/result", "--worker"]
        sealed_data = None
        if args.sealed:
            cmd.insert(3, "-i")
            cmd.append("--sealed-from-stdin")
            sealed_data = args.sealed.read_bytes()
        worker_result = invoke(cmd, Path(staging), 400, sealed_data)

    if worker_result["status"]:
        (args.out / "worker.log").write_text(worker_result["output"])
        print("grading container failed; see worker.log", file=sys.stderr)
        raise SystemExit(1)
    result = json.loads(worker_result["output"])
    summaries = {}
    for name, step in result.pop("stages").items():
        log = step.pop("output")
        (args.out / f"{name}.log").write_text(log)
        if step["status"] and not args.sealed and "diagnostic" not in result:
            if step["status"] == 124:
                result["diagnostic"] = f"{name}: verification timed out"
            else:
                result["diagnostic"] = f"{name}: " + log[-1800:]
        summaries[name] = step
    result["stages"] = summaries
    evidence = {"flags": PROOF_FLAGS, "image": args.image, "arm": args.arm, "revision": args.revision}
    result["evidence"] = evidence
    text = json.dumps(result, indent=2)
    (args.out / "result.json").write_text(text + "\n")
    print(text)


if __name__ == "__main__":
    main()
