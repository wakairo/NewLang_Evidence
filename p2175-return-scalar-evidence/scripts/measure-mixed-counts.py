"""Measure each frozen mixed-exit witness across registered product sizes."""

import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path


def resize(text, count):
    if count == 1:
        text = re.sub(r", sibling: (?:u8|usize)", "", text, count=1)
        text = re.sub(r", sibling: (?:u8|usize)\(\d+\)", "", text)
        text = re.sub(
            r"^    (?:let \w+ = \w+@sibling|\w*(?:sibling|preserved)\w*);\n",
            "",
            text,
            flags=re.MULTILINE,
        )
    if count <= 2:
        text = re.sub(r", tag: (?:u8|usize)", "", text, count=1)
        return re.sub(r", tag: (?:u8|usize)\(\d+\)", "", text)
    extra = [f"spare{index}" for index in range(3, count)]
    declaration = "".join(f", {name}: u8" for name in extra)
    construction = "".join(f", {name}: u8(17)" for name in extra)
    text = re.sub(
        r"(, tag: (?:u8|usize)) }", rf"\g<1>{declaration} }}", text, count=1
    )
    return re.sub(r"(, tag: (?:u8|usize)\(\d+\)) }", rf"\g<1>{construction} }}", text)


def main():
    source_dir, output, compiler = (Path(value).resolve() for value in sys.argv[1:])
    output.mkdir()
    rows = []
    for sample in ("mixed-unit", "mixed-distinct-types"):
        original = (source_dir / f"{sample}.nl").read_bytes()
        for count in range(1, 18):
            source = resize(original.decode("ascii"), count).encode("ascii")
            if count == 3:
                assert source == original
            stem = output / f"{sample}-{count:02}"
            source_file = stem.with_suffix(".nl")
            source_file.write_bytes(source)
            argv = [str(compiler), "--check", str(source_file)]
            result = subprocess.run(argv, capture_output=True)
            stem.with_suffix(".stdout").write_bytes(result.stdout)
            stem.with_suffix(".stderr").write_bytes(result.stderr)
            rows.append({
                "sample": sample,
                "fields": count,
                "argv": argv,
                "source_bytes": len(source),
                "source_sha256": hashlib.sha256(source).hexdigest(),
                "check": result.returncode,
                "stdout_bytes": len(result.stdout),
                "diagnostic": result.stderr.decode(),
            })
    (output / "results.json").write_text(json.dumps(rows, indent=2) + "\n")
    for row in rows:
        assert not row["stdout_bytes"], row
        if row["fields"] <= 16:
            assert row["check"] == 0 and not row["diagnostic"], row
        else:
            assert row["check"] == 3 and "P3-RESOURCE-LIMIT" in row["diagnostic"], row
    print("Both mixed inputs accepted field counts 1–16. Count 17 reached P3-RESOURCE-LIMIT.")


if __name__ == "__main__":
    main()
