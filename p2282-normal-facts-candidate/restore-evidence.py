"""Independently restore each archived member from a fetched Git tree."""
from hashlib import sha256
import json
from pathlib import PurePosixPath
import subprocess
import sys
import tarfile

repo, commit, cohort = sys.argv[1:]
manifest = subprocess.check_output(["git", "-C", repo, "show", f"{commit}:{cohort}/manifest.json"])
entries = {row["path"]: row for row in json.loads(manifest)}
restored = {}
with subprocess.Popen(["git", "-C", repo, "archive", commit, cohort], stdout=subprocess.PIPE) as proc:
    with tarfile.open(fileobj=proc.stdout, mode="r|*") as tar:
        for member in tar:
            if member.isdir():
                continue
            assert member.isfile(), member.name
            rel = PurePosixPath(member.name).relative_to(cohort).as_posix()
            content = tar.extractfile(member).read()
            if rel == "manifest.json":
                assert content == manifest
            else:
                assert rel not in restored, rel
                restored[rel] = dict(path=rel, bytes=len(content), sha256=sha256(content).hexdigest())
    assert proc.wait() == 0
assert restored == entries
print(json.dumps(dict(files=len(restored),
                      bytes=sum(row["bytes"] for row in restored.values()),
                      manifest_sha256=sha256(manifest).hexdigest())))
