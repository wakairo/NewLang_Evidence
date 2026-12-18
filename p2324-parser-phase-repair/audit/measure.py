from pathlib import Path
import hashlib
import json
import re
import subprocess
import sys

root = Path(__file__).resolve().parent.parent
first = root / "first"
label = sys.argv[1]
out = root / "raw" / label
out.mkdir(exist_ok=True)
if label == "first":
    recursive = (first / "recursive_type_test.c.original").read_text()
    strings = re.search(r'const char \*outside\[\] = \{(.*?)\};', recursive, re.S)
    originals = re.findall(r'"(.*?)"', strings[1])
    assert len(originals) == 8
    for index, text in enumerate(originals):
        (first / f"outside-{index}.nl").write_bytes(text.encode())
    source = (first / "source_slice_test.c.original").read_text()
    assert source.count('"Option<u32>::None"') == 1
    (first / "p5-fragment.nl").write_bytes(b"Option<u32>::None")
    (first / "p5-entry.nl").write_bytes(
        b"fn main()->unit{let missing=Option<u32>::None; "
        b"let actual=match missing { None=>{u32(41)}, Some(value)=>{value}, }; "
        b"assert(actual==u32(41)); unit}\n"
    )
    for name, text in {
        "ref-u8": "struct N{a:Option<ref<read,u8>>,b:u8}",
        "result-ref": "fn get()->Result<u8, ref<read,u8>>{Result<u8, ref<read,u8>>::Ok(u8(3))}",
        "sum-ref-self": "sum Named { Next(ref<read,Named>) }",
        "sum-ptr-u8": "sum Named { Next(ptr<u8>) }",
        "missing-ptr": "struct N{a:Option<ptr<Missing>>,b:u8}",
        "scalar-ptr": "struct N{a:Option<ptr<u8>>,b:u8}",
        "legal-recursive": "struct N{a:Option<ptr<N>>,b:u8}fn main()->unit{let n=N{a:Option<ptr<N>>::None,b:u8(7)};n;unit}",
    }.items():
        (first / (name + ".nl")).write_bytes(text.encode())
    (first / "inputs.sha256").write_text("".join(
        f"{hashlib.sha256(path.read_bytes()).hexdigest()}  {path.name}\n"
        for path in sorted(first.iterdir()) if path.name != "inputs.sha256"))
results = {}

for path in sorted(first.glob("*.nl")):
    stem = path.stem
    staged = out / (stem + ".existing.c")
    sentinel = b"/* original output artifact */\n"
    staged.write_bytes(sentinel)
    before = staged.stat()
    fragment = stem == "p5-fragment"
    commands = {"probe": [root / "audit/parse-probe", "fragment" if fragment else "unit", path]}
    if not fragment:
        compiler = root / "clang/newlangc"
        commands.update({"check": [compiler, "--check", path],
                         "stdout": [compiler, path],
                         "named": [compiler, "--emit-c17-to", staged, path],
                         "absent": [compiler, "--emit-c17-to", out / (stem + ".absent.c"), path]})
    record = {}
    for key, command in commands.items():
        ran = subprocess.run(command, capture_output=True, timeout=45)
        (out / f"{stem}.{key}.stdout").write_bytes(ran.stdout)
        (out / f"{stem}.{key}.stderr").write_bytes(ran.stderr)
        record[key] = [ran.returncode, len(ran.stdout), ran.stderr.decode().splitlines()[:1]]
    after = staged.stat()
    record["preserved"] = staged.read_bytes() == sentinel and before.st_ino == after.st_ino and before.st_mtime_ns == after.st_mtime_ns
    record["absent_output_preserved"] = not (out / (stem + ".absent.c")).exists()
    record["phases"] = (out / f"{stem}.probe.stdout").read_text().strip().splitlines()
    results[stem] = record
    print(stem, *record["phases"], record.get("check"), record.get("stdout"),
          f"preserved={record['preserved']} absent={record['absent_output_preserved']}")
(out / "results.json").write_text(json.dumps(results, indent=2) + "\n")
