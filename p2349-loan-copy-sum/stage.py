import hashlib
import json
from pathlib import Path
import re
import sys

raw = Path(__file__).resolve().parent
extensions = {'.nl', '.c', '.stdout', '.stderr', '.txt', '.json', '.log', '.xml', '.diff', '.py', '.md', '.sha256'}
blocked = re.compile(rb'gh[pousr]_[A-Za-z0-9]{30,}|[?&](?:sig|token)=[^\s]+')


def files(root):
    return sorted(p for p in root.rglob('*') if p.is_file())


def manifest(root):
    return {path.relative_to(root).as_posix(): {
        'bytes': path.stat().st_size,
        'sha256': hashlib.sha256(path.read_bytes()).hexdigest(),
    } for path in files(root) if path.name != 'MANIFEST.json'}


def stage(dest):
    dest.mkdir()
    omit = {'main-get.json', 'archive-working-directory.txt'}
    roots = ('first-main', 'first-2348', 'candidate-first', 'qualified-first', 'copy-product-sibling')
    paths = [(p, p.relative_to(raw)) for p in sorted(raw.iterdir()) if p.is_file() and p.name not in omit]
    for name in roots:
        paths.extend((p, p.relative_to(raw)) for p in files(raw / name))
    for name, label in (('first', 'first-inputs'), ('option-a-array-independent', 'option-a')):
        source = raw.parent / name
        paths.extend((p, Path(label) / p.relative_to(source)) for p in files(source))
    for src, target in paths:
        if src.suffix not in extensions:
            continue
        assert not src.is_symlink(), src
        content = src.read_bytes()
        if blocked.search(content) or b'\0' in content:
            raise ValueError(f'unexpected non-source or log content: {src}')
        path = dest / target
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
    (dest / 'MANIFEST.json').write_text(json.dumps(manifest(dest), indent=2) + '\n')


def verify(dest, expected):
    payload = (dest / 'MANIFEST.json').read_bytes()
    assert payload == expected.read_bytes()
    saved = json.loads(payload)
    assert saved == manifest(dest)
    assert not any(p.is_symlink() for p in dest.rglob('*'))
    print(f'{len(saved)} members, {sum(x["bytes"] for x in saved.values())} bytes, '
          f'MANIFEST SHA-256 {hashlib.sha256(payload).hexdigest()}')


if sys.argv[1] == 'stage':
    stage(Path(sys.argv[2]))
else:
    verify(Path(sys.argv[2]), Path(sys.argv[3]))
