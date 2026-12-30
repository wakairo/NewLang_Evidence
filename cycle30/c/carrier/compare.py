#!/usr/bin/env python3
"""Compare the original record and a payload-free record on authorized local sources."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
import tempfile

REVISION = "e165edcdaee105632f821ff88d74baec78dddc5b"
IDENTITY = re.compile(rb"(?m)^( \* newlangc [^\n]*, sources sha256:)[a-f0-9]{64}$")
MARKER = b"kept existing destination\n"

def run(cli, options, source, cwd):
    answer = subprocess.run([cli, *options, source], cwd=cwd, capture_output=True, timeout=120)
    return answer.returncode, answer.stdout, answer.stderr

def digest(data):
    return sha256(data).hexdigest()

def record(outcome):
    status, stdout, stderr = outcome
    return {"exit": status, "stdout_sha256": digest(stdout), "stderr_sha256": digest(stderr)}

def scoped_case(binaries, source, root, work):
    checks = [run(cli, ["--check"], source, root) for cli in binaries]
    assert checks[0] == checks[1], (source, checks)
    output = work / "existing.c"
    emissions, source_bytes = [], []
    for cli in binaries:
        output.write_bytes(MARKER)
        result = run(cli, ["--emit-c17-to", output], source, root)
        emissions.append(result)
        source_bytes.append(output.read_bytes())
        if result[0]:
            missing = work / "missing.c"
            assert not missing.exists()
            assert run(cli, ["--emit-c17-to", missing], source, root)[0] == result[0]
            assert not missing.exists()
    assert emissions[0] == emissions[1], (source, emissions)
    if emissions[0][0]:
        assert source_bytes == [MARKER, MARKER], source
        native = None
    else:
        assert source_bytes[0] != MARKER, source
        for index, data in enumerate(source_bytes):
            source_bytes[index] = IDENTITY.sub(rb"\1<source-identity>", data, count=1)
        assert source_bytes[0] == source_bytes[1], source
        native = []
        for label, flags in [
            ("strict", []),
            ("sanitized", ["-fsanitize=address,undefined", "-fno-sanitize-recover=all", "-fno-pie", "-no-pie"]),
        ]:
            bin_file = work / "program"
            subprocess.run(["gcc-14", "-std=c17", "-pedantic-errors", "-O1",
                            *flags, output, "-o", bin_file], capture_output=True, check=True, timeout=60)
            result = subprocess.run([bin_file], capture_output=True, check=True, timeout=30)
            native.append({"build": label, "exit": result.returncode, "stdout_sha256": digest(result.stdout)})
    return {"name": source.name, "source_sha256": digest(source.read_bytes()), "check": record(checks[0]),
            "emit": record(emissions[0]), "comparable_output_sha256": digest(source_bytes[0]), "native": native}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline", type=lambda value: Path(value).resolve())
    parser.add_argument("presence", type=lambda value: Path(value).resolve())
    parser.add_argument("repo", type=lambda value: Path(value).resolve())
    parser.add_argument("fixtures", type=lambda value: Path(value).resolve())
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    binaries = args.baseline, args.presence
    paths = subprocess.check_output(["git", "ls-tree", "-rz", "--name-only", REVISION], cwd=args.repo)
    sources = [Path(row.decode()) for row in paths.split(b"\0") if row.endswith(b".nl")]

    def tracked(source):
        assert (args.repo / source).is_file(), source
        outcomes = [run(cli, ["--check"], source, args.repo) for cli in binaries]
        return {"name": source.as_posix(), "matches": outcomes[0] == outcomes[1], **record(outcomes[0])}

    with ThreadPoolExecutor(max_workers=3) as executor:
        corpus = list(executor.map(tracked, sources))
    with tempfile.TemporaryDirectory() as scratch:
        work = Path(scratch)
        scoped = [scoped_case(binaries, path, args.fixtures, work)
                  for path in sorted(args.fixtures.glob("*.nl"))]
    summary = {
        "source_revision": REVISION, "binaries": [digest(cli.read_bytes()) for cli in binaries],
        "tracked_check": {"matches": sum(row["matches"] for row in corpus), "count": len(corpus)},
        "scoped_dual_entry_and_native": scoped,
    }
    args.output.write_text(json.dumps(summary, indent=2) + "\n")
    args.output.with_name("tracked-check.tsv").write_text(
        "source\tmatches\tcheck-exit\tstdout-sha256\tstderr-sha256\n" +
        "".join(f'{row["name"]}\t{row["matches"]}\t{row["exit"]}\t{row["stdout_sha256"]}\t{row["stderr_sha256"]}\n' for row in corpus)
    )
    assert all(row["matches"] for row in corpus)
    print("Tracked normal CHECK", summary["tracked_check"])
    print("Carrier controls", len(scoped))

if __name__ == "__main__":
    main()
