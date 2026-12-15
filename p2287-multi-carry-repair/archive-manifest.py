"""Manifest and restore check for P2287 evidence and checked sentinels."""
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

mode, cohort = sys.argv[1], Path(sys.argv[2])
token_patterns = (
    rb"\b(?:gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,})\b",
    rb"\b(?:AKIA|ASIA)[A-Z0-9]{16}\b",
    rb"-----BEGIN [A-Z ]*PRIVATE KEY-----",
    rb"(?i)authorization\s*:\s*bearer\s+(?!\*\*\*)\S+",
    rb"(?i)[?&](?:x-amz-signature|x-goog-signature|sig|access_token)=(?!\*\*\*)[^\s&#]+",
    rb"(?im)^(?:GITHUB_TOKEN|GH_TOKEN|AWS_SECRET_ACCESS_KEY|OPENAI_API_KEY)\s*=\s*(?!\*\*\*)\S+",
)


def read(path):
    if path.is_symlink() or not path.is_file():
        raise ValueError(f"Unexpected non-file: {path.name}")
    data = path.read_bytes()
    # These two byte strings are the tracked P2234 and P1123 no-clobber sentinels.
    if data in (b"complete prior C output\x00\xff\n", b"P1123 original named bytes\x00\xff\n"):
        return data
    data.decode("utf-8")
    if b"\0" in data or any(re.search(pattern, data) for pattern in token_patterns):
        raise ValueError(f"Non-text or restricted member: {path.name}")
    return data


def rows():
    entries = []
    for path in sorted(cohort.rglob("*")):
        rel = path.relative_to(cohort).as_posix()
        if rel == "manifest.json" or (path.is_dir() and not path.is_symlink()):
            continue
        data = read(path)
        entries.append(dict(path=rel, bytes=len(data), sha256=sha256(data).hexdigest()))
    return entries


manifest = cohort / "manifest.json"
entries = rows()
if mode == "stage":
    assert not manifest.exists()
    manifest.write_text(json.dumps(entries, indent=2) + "\n")
elif mode == "verify":
    assert entries == json.loads(read(manifest)), "Integrity check failed"
else:
    raise ValueError(mode)
print(json.dumps(dict(files=len(entries), bytes=sum(row["bytes"] for row in entries),
                      manifest_sha256=sha256(read(manifest)).hexdigest())))
