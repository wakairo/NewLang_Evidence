"""Record which production entry points the real checked inputs reach."""
import hashlib
import json
from pathlib import Path
import subprocess

root = Path.cwd()
proof = root / "raw/route-61034a5/route-observations"
proof.mkdir(exist_ok=False)
compiler = root / "release-final/newlangc"
observer = root / "release-final/p2186_entry_gate"
fixtures = {
    "ordinary-scalar": ("tests/p2186/route.nl", 0, 0),
    "ordinary-field": ("tests/p2186/entry.nl", 0, 0),
    "guarded-quantity": ("tests/p1699/source/unit-product.nl", 1, 3),
    "standalone-quantity": ("tests/p1694/source/tail-div.nl", 1, 3),
}
rows = []
for name, (relative, plans, emissions) in fixtures.items():
    source = root / "source" / relative
    observed = subprocess.run([observer, "observe", source], capture_output=True)
    clean = subprocess.run([compiler, source], capture_output=True)
    assert observed.returncode == clean.returncode == 0
    assert not clean.stderr
    assert observed.stdout and observed.stdout == clean.stdout
    assert observed.stderr.decode() == (
        f"entry world: 1\nquantity entry plans after CHECK: {plans}\n"
        f"quantity probes after CHECK: {emissions}\n"
    )
    (proof / (name + ".c")).write_bytes(clean.stdout)
    (proof / (name + ".stderr")).write_bytes(observed.stderr)
    rows.append({
        "fixture":relative, "source_sha256":hashlib.sha256(source.read_bytes()).hexdigest(),
        "entry_world":True, "quantity_entry_plans":plans, "quantity_emit_calls":emissions,
        "c_bytes":len(clean.stdout), "c_sha256":hashlib.sha256(clean.stdout).hexdigest(),
        "commands":[[str(observer),"observe",str(source)],[str(compiler),str(source)]],
    })
(proof / "routes.json").write_text(json.dumps(rows, indent=2) + "\n")
for row in rows:
    print(row["fixture"],row["quantity_entry_plans"],row["quantity_emit_calls"],row["c_bytes"])
