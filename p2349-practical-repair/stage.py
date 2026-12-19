import hashlib
import json
from pathlib import Path
import re
import sys

root = Path(__file__).resolve().parent
runs = ('first-inputs', 'old-head', 'dependency', 'discriminants', 'discriminants-old',
        'discriminants-dependency', 'occurrence-pair', 'loop-first', 'exact-payload',
        'negative-probes', 'singleton', 'strict-final', 'p1217-final-gcc', 'p1217-final-asan')
allowed = {'.nl', '.c', '.stdout', '.stderr', '.txt', '.json', '.log', '.xml', '.diff', '.py', '.md', '.sha256'}
credential = re.compile(rb'gh[pousr]_[A-Za-z0-9]{30,}|[?&](?:sig|token)=[^\s]+')


def files(folder):
    return (p for p in sorted(folder.rglob('*')) if p.is_file())


def manifest(folder):
    return {p.relative_to(folder).as_posix(): {
        'bytes': p.stat().st_size, 'sha256': hashlib.sha256(p.read_bytes()).hexdigest(),
    } for p in files(folder) if p.name != 'MANIFEST.json'}


def stage(dest):
    dest.mkdir()
    paths = [(p, p.relative_to(root)) for p in sorted(root.iterdir()) if p.is_file()]
    for run in runs:
        paths.extend((p, p.relative_to(root)) for p in files(root / run))
    review = root.parents[1] / 'option-a-real-decoder'
    for p in files(review):
        paths.append((p, Path('option-a') / p.relative_to(review)))
    for p, rel in paths:
        if p.suffix not in allowed or p.name == 'archive-directory.txt':
            continue
        content = p.read_bytes()
        if p.is_symlink() or credential.search(content) or b'\0' in content:
            raise ValueError(rel)
        target = dest / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(content)
    (dest / 'MANIFEST.json').write_text(json.dumps(manifest(dest), indent=2) + '\n')


def verify(dest, original):
    data = (dest / 'MANIFEST.json').read_bytes()
    assert data == original.read_bytes()
    rows = json.loads(data)
    assert rows == manifest(dest)
    assert not any(p.is_symlink() for p in dest.rglob('*'))
    print(f'{len(rows)} files, {sum(x["bytes"] for x in rows.values())} bytes, '
          f'MANIFEST SHA-256 {hashlib.sha256(data).hexdigest()}')


if sys.argv[1] == 'stage':
    stage(Path(sys.argv[2]))
else:
    verify(Path(sys.argv[2]), Path(sys.argv[3]))
