import pathlib
import subprocess

root = pathlib.Path(__file__).resolve().parent
for name, arguments in {
    "c-required-single-carry": ("usize", "3"),
    "c-named-continue-actual": ("usize", "3"),
    "c-stronger-demand": ("usize", "3"),
    "bool-break": ("bool", "3"),
    "longer-constant-chain": ("usize", "3"),
    "finite-decrement-to-floor": ("usize", "3"),
    "entry-first-proof-preserved": ("usize", "8"),
    "c-reachable-low-continue": ("P14-CONTINUE-RANGE",),
    "c-boundary-made-reachable": ("P14-CONTINUE-RANGE",),
    "longer-chain-reachable-low": ("P14-CONTINUE-RANGE",),
    "bool-break-reachable-bad": ("P14-CONTINUE-RANGE",),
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
