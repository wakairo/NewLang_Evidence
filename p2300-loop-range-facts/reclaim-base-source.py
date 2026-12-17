import hashlib
import os
from pathlib import Path
import stat
import subprocess
import sys

remote, original, pin, expected_tree = sys.argv[1:]
source = Path(original)
git = ("git", "-C", remote)
tree = subprocess.check_output((*git, "rev-parse", f"{pin}^{{tree}}"), text=True).strip()
assert tree == expected_tree
records = subprocess.check_output((*git, "ls-tree", "-r", "-z", pin)).split(b"\0")[:-1]
entries = []
with subprocess.Popen((*git, "cat-file", "--batch"), stdin=subprocess.PIPE,
                      stdout=subprocess.PIPE) as p:
    for record in records:
        mode, kind, named = record.split(b" ", 2)
        oid, raw = named.split(b"\t", 1)
        relative = os.fsdecode(raw)
        local = source / relative
        assert kind == b"blob", relative
        assert not local.is_absolute() or local.is_relative_to(source), relative
        p.stdin.write(oid + b"\n")
        p.stdin.flush()
        seen, typ, size = p.stdout.readline().split()
        contents = p.stdout.read(int(size))
        assert seen == oid and typ == b"blob" and p.stdout.read(1) == b"\n", relative
        if mode == b"120000":
            assert local.is_symlink() and os.fsencode(os.readlink(local)) == contents
        else:
            assert local.is_file() and not local.is_symlink(), relative
            assert bool(local.stat().st_mode & stat.S_IXUSR) == (mode == b"100755"), relative
            assert local.read_bytes() == contents, relative
        entries.append((relative, int(size), hashlib.sha256(contents).hexdigest()))
    p.stdin.close()
    assert p.wait() == 0
print(f"{len(entries)} tracked paths matched restored remote blobs")
print(f"{sum(size for _, size, _ in entries)} file bytes")
print(f"{pin} {tree}")
print("Ordered member SHA-256", hashlib.sha256(
    "".join(f"{path}\t{size}\t{digest}\n" for path, size, digest in entries).encode()
).hexdigest())
