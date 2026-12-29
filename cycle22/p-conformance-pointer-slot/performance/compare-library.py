"""Check public C/header output, allowing only the generator identity to vary."""
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory

from importlib import import_module

execute = import_module("measure-public").execute
root = Path(__file__).resolve().parent
source, baseline, fixed, trial, observed, output = [Path(arg).resolve() for arg in sys.argv[1:]]
versions = {"baseline": baseline, "fixed": fixed, "trial": trial}
expected = {row["version"]: row["generated_sha256"]
            for row in (json.loads(line) for line in observed.read_text().splitlines())
            if row["case"] == "oneside/r19-L01-298-9.nl"}
source_identity = re.compile(rb" \* newlangc [^,\n]+, sources [^\n]+\r?\n")
rows = {}
bodies = {}
for version, compiler in versions.items():
    with TemporaryDirectory(dir=output.parent) as temporary:
        directory = Path(temporary)
        result, log = execute([compiler, "--emit-c-library", "lib", source], directory)
        assert result["outcome"] == "accept", log
        records = {}
        for name in ("lib.c", "lib.h"):
            content = (directory / name).read_bytes()
            digest = sha256(content).hexdigest()
            assert digest == expected[version][name], (version, name, digest)
            first, identity, remaining = content.split(b"\n", 2)
            assert first.startswith(b"/* Generated from ")
            assert source_identity.fullmatch(identity + b"\n"), identity
            normalized = first + b"\n" + remaining
            assert bodies.setdefault(name, normalized) == normalized, (version, name)
            records[name] = {"sha256": digest,
                             "generator_identity": identity.decode(),
                             "normalized_sha256": sha256(normalized).hexdigest(),
                             "bytes": len(content)}
        rows[version] = records
    print(version, "matches timed output; generated implementation and header match", flush=True)
output.write_text(json.dumps(rows, ensure_ascii=False, indent=2) + "\n")
