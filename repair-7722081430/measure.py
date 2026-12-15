"""Record each CLI phase independently for the seven tests in RELEASE 7722081430."""
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
import sys

source_root, compiler, destination = [Path(arg).resolve() for arg in sys.argv[1:]]
destination.mkdir(exist_ok=False, parents=True)
cases = {
    "p1703": ("p1703/source", [
        "wrong-guard", "overflow-bound", "long-queue", "short-queue", "maximum",
        "scalar-control", "no-overhead", "no-decision", "wrong-binding", "known-actual",
    ]),
    "p1217": ("p1217/sources", ["06-no-write-control", "07-no-write-scalar-control",
        "08-no-write-literal-entry-control"]),
    "c254": ("p1188/c254/sources", ["90-third-prefix-copy", "91-call-root",
        "92-outer-quantity", "93-ending-loan", "94-source-order", "95-shadow-quantity",
        "06-prefix-retention-control"]),
    "p1347": ("p1347", ["N-third-call", "N-extra-original", "N-wrong-type",
                        "N-ended-loan", "A-updated-caller"]),
    "p1351": ("p1351", ["N-two-inner", "N-extra-wrapper", "N-wrong-type",
                        "N-ended-loan", "A-wrapper"]),
    "p1355": ("p1355", ["N-two-inner", "N-extra-wrapper", "N-wrong-argument",
                        "N-ended-loan", "A-input83"]),
    "p1359": ("p1359", ["N-third-call", "N-wrong-argument", "N-ended-loan", "A-two-inputs"]),
}
def state(path):
    if not path.exists():
        return None
    stat = path.stat()
    data = path.read_bytes()
    return {"bytes": len(data), "sha256": sha256(data).hexdigest(),
            "inode": stat.st_ino, "mtime_ns": stat.st_mtime_ns}
def invoke(label, args, work):
    cmd = [str(compiler), *map(str, args)]
    result = subprocess.run(cmd, capture_output=True, timeout=120)
    (work / (label + ".stdout")).write_bytes(result.stdout)
    (work / (label + ".stderr")).write_bytes(result.stderr)
    (work / (label + ".status")).write_text(str(result.returncode) + "\n")
    m = re.search(rb"(?:error|warning)\([^)]*\)\[([^]]+)\]", result.stderr)
    return {"argv": cmd, "status": result.returncode, "stdout_bytes": len(result.stdout),
            "stderr_bytes": len(result.stderr),
            "first_diagnostic": m[1].decode() if m else None}

results = []
for group, (folder, names) in cases.items():
    for name in names:
        src = source_root / "tests" / folder / (name + ".nl")
        work = destination / group / name
        work.mkdir(parents=True)
        src_bytes = src.read_bytes()
        (work / "source.nl").write_bytes(src_bytes)
        existing, absent = work / "existing.c", work / "absent.c"
        sentinel = b"/* Prior named C17 output preserved */\n"
        existing.write_bytes(sentinel)
        before = state(existing)
        record = {"group": group, "name": name, "path": str(src.relative_to(source_root)),
                  "source_bytes": len(src_bytes), "source_sha256": sha256(src_bytes).hexdigest()}
        record["check"] = invoke("check", ["--check", src], work)
        record["emit"] = invoke("emit", [src], work)
        record["existing"] = invoke("existing", ["--emit-c17-to", existing, src], work)
        record["absent"] = invoke("absent", ["--emit-c17-to", absent, src], work)
        after = state(existing)
        record.update(before=before, after=after, absent_after=state(absent),
                      temp_files=sorted(p.name for p in work.glob("*.tmp.*")))
        record["no_clobber"] = (after == before and existing.read_bytes() == sentinel and
                                not absent.exists() and not record["temp_files"])
        record["matching_output"] = (absent.exists() and
                                     existing.read_bytes() == absent.read_bytes() ==
                                     (work / "emit.stdout").read_bytes())
        (work / "receipt.json").write_text(json.dumps(record, indent=2) + "\n")
        results.append(record)
(destination / "summary.json").write_text(json.dumps(results, indent=2) + "\n")
for row in results:
    modes = ("check", "emit", "existing", "absent")
    print(row["group"], row["name"],
          "status=" + "/".join(str(row[m]["status"]) for m in modes),
          "diag=" + "/".join(row[m]["first_diagnostic"] or "-" for m in modes),
          "stdout=" + "/".join(str(row[m]["stdout_bytes"]) for m in modes),
          "no_clobber=" + str(row["no_clobber"]),
          "matching_output=" + str(row["matching_output"]))
