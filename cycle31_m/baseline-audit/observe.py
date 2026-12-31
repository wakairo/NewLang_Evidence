"""Record normal CHECK, named C17 and the ordinary summary audit on fixed sources."""

from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys

binary = Path(sys.argv[1]).resolve()
root = Path(__file__).resolve().parent
outputs = root / "output"
outputs.mkdir(exist_ok=True)
expected = {
    "need": "grow",
    "no-need": "grow",
    "renamed-need": "resize_ticket",
    "renamed-no-need": "resize_ticket",
    "relay": "grow",
    "bodyless-caller": None,
}
observations = {}
for name, target in expected.items():
    source = root / (name + ".nl")
    name_c = outputs / (name + ".c")
    sentinel = b"prior C17 contents\n"
    name_c.write_bytes(sentinel)
    results = {}
    for mode, options in (
        ("check", ["--check"]),
        ("c17", ["--emit-c17-to", name_c.relative_to(root)]),
        ("audit", ["--audit-summaries"]),
        ("definitions", ["--trace-definition-proofs"]),
    ):
        result = subprocess.run([str(binary), *options, source.name], cwd=root,
                                capture_output=True, text=True, timeout=25)
        results[mode] = {"exit": result.returncode, "stdout": result.stdout, "stderr": result.stderr}
    results["source_sha256"] = sha256(source.read_bytes()).hexdigest()
    if target is not None:
        assert results["check"]["exit"] == results["c17"]["exit"] == results["audit"]["exit"] == 0
        audit = [json.loads(line) for line in results["audit"]["stdout"].splitlines()]
        definition, = [d for d in audit if d.get("function") == target]
        assert definition["collected"] and not definition["relations"]
        invocations = [d for d in audit if d.get("call") == target]
        assert invocations and all(call["passed"] and not call["answered"] for call in invocations)
        results["selected_audit"] = {"definition": definition, "calls": len(invocations),
                                     "answered": sum(bool(d["answered"]) for d in invocations)}
        results["generated_c_sha256"] = sha256(name_c.read_bytes()).hexdigest()
    else:
        for mode in ("check", "c17"):
            assert results[mode]["exit"] == 3
        assert name_c.read_bytes() == sentinel
        results["existing_c_retained"] = True
    observations[name] = results
    print(name, results["check"]["exit"], results["c17"]["exit"],
          results.get("selected_audit", results["check"]["stderr"].strip()))
document = {"compiler_sha256": sha256(binary.read_bytes()).hexdigest(), "observations": observations}
(root / "results.json").write_text(json.dumps(document, indent=2, sort_keys=True) + "\n")
