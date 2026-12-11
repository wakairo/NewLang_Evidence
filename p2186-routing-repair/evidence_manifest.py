"""Make and verify the byte-level receipt for the P6 Trial 10 cohort."""

import argparse
import hashlib
import json
from pathlib import Path
import subprocess


MANIFEST = "manifest.json"


def members(root):
    result = []
    for member in sorted(root.rglob("*")):
        if member.is_symlink():
            raise ValueError(f"unexpected symbolic link {member}")
        if member.is_dir():
            continue
        name = member.relative_to(root).as_posix()
        if not member.is_file() or name.startswith("."):
            raise ValueError(f"unexpected member {name}")
        if name == MANIFEST:
            continue
        data = member.read_bytes()
        result.append({
            "path": name, "bytes": len(data),
            "sha256": hashlib.sha256(data).hexdigest(),
        })
    if not result:
        raise ValueError("empty evidence cohort")
    return {
        "member_count": len(result),
        "total_bytes": sum(entry["bytes"] for entry in result),
        "members": result,
    }


def verify_tracked(root, paths):
    tracked = subprocess.check_output(
        ["git", "-C", str(root), "ls-files", "-z"], text=True)
    expected = set(paths) | {MANIFEST}
    actual = set(tracked.rstrip("\0").split("\0"))
    if actual != expected:
        raise ValueError(f"tracked member set differs: {actual ^ expected}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("make", "verify"))
    parser.add_argument("cohort", type=Path)
    args = parser.parse_args()
    cohort = args.cohort.resolve(strict=True)
    manifest = cohort / MANIFEST
    actual = members(cohort)
    if args.mode == "make":
        manifest.write_text(json.dumps(actual, ensure_ascii=False, indent=2) + "\n")
    else:
        expected = json.loads(manifest.read_bytes())
        if actual != expected:
            raise ValueError("cohort members or byte digests differ from manifest")
        verify_tracked(cohort, (entry["path"] for entry in actual["members"]))
    print(json.dumps({
        "member_count": actual["member_count"],
        "total_bytes": actual["total_bytes"],
        "manifest_sha256": hashlib.sha256(manifest.read_bytes()).hexdigest(),
    }))


if __name__ == "__main__":
    main()
