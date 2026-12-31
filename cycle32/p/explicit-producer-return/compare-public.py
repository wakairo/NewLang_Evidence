import csv
import hashlib
import re
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

source_root, sequential_root = map(Path, sys.argv[1:3])
reference = Path(sys.argv[3])
baseline, candidate = map(Path, sys.argv[4:])
compiler_metadata = re.compile(rb"(sources sha256:)[a-f0-9]{64}\n")
diagnostic = re.compile(rb'error\([^)]+\)\[([^\]]+)\]')
rows = csv.DictReader(reference.open(), delimiter='\t')
print("input\tcheck\tcheck diagnostic\temit\temit diagnostic\tprotected or unchanged C")
with TemporaryDirectory() as directory:
    destination = Path(directory) / "out"
    for row in rows:
        source = source_root / row["source"]
        if row["source"].startswith("sequential/"):
            source = sequential_root / row["source"]
        assert hashlib.sha256(source.read_bytes()).hexdigest() == row["sha256"]
        entry = row["entry"]
        outputs = [destination.with_suffix(".c")]
        if entry == "--emit-c-library":
            outputs.append(destination.with_suffix(".h"))
            target = destination
        else:
            target = outputs[0]
        results = []
        for compiler in (baseline, candidate):
            cases = []
            for command in ((compiler,"--check",source),(compiler,entry,target,source)):
                for output in outputs:
                    output.write_bytes(b"prior named output\n")
                result = subprocess.run(command, capture_output=True, timeout=60)
                match = diagnostic.search(result.stderr)
                cases += [result.returncode,match[1].decode() if match else "-"]
            emitted = [output.read_bytes() for output in outputs]
            if result.returncode:
                assert emitted == [b"prior named output\n"] * len(outputs)
            results.append((cases, [compiler_metadata.sub(rb"\1<compiler-source-digest>\n", payload) for payload in emitted]))
        assert results[0] == results[1], (source, results[0][0], results[1][0])
        print(row["source"], *results[1][0], "yes", sep="\t", flush=True)
