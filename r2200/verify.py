from hashlib import sha256
from pathlib import Path
import csv
import io
import os
import re
import stat
import subprocess
import sys
import tarfile

root = Path(sys.argv[1]).resolve()
outer_digest = sys.argv[2]
manifest_path = "r2200/MANIFEST.tsv"
manifest = (root / manifest_path).read_bytes()
assert sha256(manifest).hexdigest() == outer_digest
encoding = manifest.decode("utf-8", errors="strict")
rows = csv.DictReader(io.StringIO(encoding), delimiter="\t")
claimed = {}
for row in rows:
    path = row["archive_path"]
    parts = Path(path).parts
    assert parts and not path.startswith("/") and ".." not in parts
    assert path == Path(path).as_posix() and path != manifest_path and path not in claimed
    assert re.fullmatch(r"[0-9a-f]{64}", row["sha256"])
    assert row["git_mode"] in {"100644", "100755"}
    claimed[path] = (int(row["bytes"]), row["sha256"], row["git_mode"])

actual = {}
for directory, children, files in os.walk(root, followlinks=False):
    if Path(directory) == root and ".git" in children:
        children.remove(".git")
    assert all(not (Path(directory) / child).is_symlink() for child in children)
    for name in files:
        path = Path(directory) / name
        assert path.is_file() and not path.is_symlink()
        rel = path.relative_to(root).as_posix()
        assert rel not in actual
        data = path.read_bytes()
        mode = "100755" if path.stat().st_mode & stat.S_IXUSR else "100644"
        actual[rel] = (len(data), sha256(data).hexdigest(), mode)
assert actual.pop(manifest_path)[:2] == (len(manifest), outer_digest)
assert actual.keys() == claimed.keys()
assert actual == claimed

tree = subprocess.check_output(["git", "-C", root, "ls-tree", "-r", "-z", "HEAD"])
entries = {}
for item in tree.split(b"\0"):
    if not item:
        continue
    prefix, path = item.split(b"\t", 1)
    mode, kind, _ = prefix.decode().split()
    assert kind == "blob" and path.decode() not in entries
    entries[path.decode()] = mode
assert entries.pop(manifest_path) == "100644"
assert entries == {path: value[2] for path, value in claimed.items()}

first = root / "r2200/first"
assert sha256((first / "MANIFEST.txt").read_bytes()).hexdigest() == "dbbc6d5d7349adcdae1f97414e32ee1ad08f66ff93516b7e034d251b3f863867"
with tarfile.open(first / "first-evidence.tar.gz") as sealed:
    original_members = (first / "MANIFEST.txt").read_text().splitlines()[1:]
    assert len(original_members) == 23
    member_names = {member.name for member in sealed.getmembers() if member.isfile()}
    assert member_names == {"MANIFEST.txt", *(row.split()[2] for row in original_members)}
    assert sealed.extractfile("MANIFEST.txt").read() == (first / "MANIFEST.txt").read_bytes()
    for row in original_members:
        expected_hash, count, name = row.split()
        original = (first / name).read_bytes()
        assert len(original) == int(count) and sha256(original).hexdigest() == expected_hash
        assert sealed.extractfile(name).read() == original

print(f"verified individual manifest members {len(claimed)}")
print(f"verified individual member payload bytes {sum(size for size, _, _ in claimed.values())}")
print(f"full worktree file count including manifest {len(claimed) + 1}")
print(f"full worktree payload bytes including manifest {len(manifest) + sum(size for size, _, _ in claimed.values())}")
print("verified sealed FIRST and all 23 extracted source/oracle members")
