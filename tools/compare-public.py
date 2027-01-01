"""Compare public results and emitted files, ignoring only the library source hash."""
import csv
import hashlib
from pathlib import Path
import re
import sys

root = Path(sys.argv[1])
base, head = (root / f"public-{side}" for side in ("base", "head"))
table = base.with_suffix(".tsv")
assert table.read_bytes() == head.with_suffix(".tsv").read_bytes()
with table.open() as stream:
    records = list(csv.DictReader(stream, delimiter="\t"))

stamp = re.compile(rb"(?m)^( \* newlangc [^\n]+, sources sha256:)[0-9a-f]{64}$")
print("source\tfile\tbase_sha256\thead_sha256\tmatching_without_source_stamp")
for row in records:
    source = row["source"]
    relative = Path(source).with_suffix("")
    for name in ("check.stderr", "check.stdout", "emit.stderr", "emit.stdout"):
        assert (base / relative / name).read_bytes() == (head / relative / name).read_bytes(), (source, name)
    if row["emit"] != "0":
        for name in ("absent.stderr", "absent.stdout"):
            left = (base / relative / name).read_bytes().replace(str(base).encode(), b"PATH")
            right = (head / relative / name).read_bytes().replace(str(head).encode(), b"PATH")
            assert left == right, (source, name)
        continue
    names = ("unit.c", "unit.h") if row["entry"] == "--emit-c-library" else ("unit.c",)
    for name in names:
        a, b = ((folder / relative / name).read_bytes() for folder in (base, head))
        match = stamp.sub(rb"\1<compiler source sha256>", a) == stamp.sub(rb"\1<compiler source sha256>", b)
        print(source, name, hashlib.sha256(a).hexdigest(), hashlib.sha256(b).hexdigest(), match, sep="\t")
        assert match, (source, name)
