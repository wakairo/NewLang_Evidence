import pathlib
import subprocess

root = pathlib.Path(__file__).resolve().parent
for name, arguments in {
    "weaker-than-entry": ("usize", "3"),
    "inductive-bool-break": ("bool", "3"),
    "stronger-preserves-dead-edge": ("usize", "8"),
    "intermediate-bound": ("usize", "3"),
    "weaken-again-after-reachability": ("usize", "2"),
    "continue-too-low": ("P14-CONTINUE-RANGE",),
    "newly-reachable-bad-edge": ("P14-CONTINUE-RANGE",),
    "invalid-bool-break": ("P14-CONTINUE-RANGE",),
}.items():
    source = (root.parent / "cases" / f"{name}.pank").read_text()
    loop = source.partition("    let observed = ")[2].partition("\n    };")[0] + "\n    }\n"
    path = root / "cases" / f"{name}.pank"
    path.write_text(loop)
    command = (str(root / "inspect"), str(path), *arguments)
    p = subprocess.run(command, capture_output=True, check=False)
    for suffix, payload in {"command": ("\n".join(command) + "\n").encode(),
                            "stdout": p.stdout, "stderr": p.stderr,
                            "status": f"{p.returncode}\n".encode()}.items():
        (root / "cases" / f"{name}.{suffix}").write_bytes(payload)
    assert p.returncode == 0 and not p.stderr, (name, p)
    print(name, p.stdout.decode().strip(), flush=True)
