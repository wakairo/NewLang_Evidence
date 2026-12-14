"""Copy and verify the P6 repair's original measurements in NewLang_Evidence."""

from hashlib import sha256
from pathlib import Path
import json
import sys


SOURCE = Path('/workspace/scratch/p2271/evidence/p6-priority')
TARGET = Path(sys.argv[2])
MANIFEST = TARGET / 'manifest.json'
EXCLUDE = {'r-p6-repair', '__pycache__', 'exact-native-clang'}
IDENTITY = {
    'issue': 2260,
    'kind': 'p6-divisor-and-result-match-repair',
    'source_head': '42be234568e36740d4bb4e485976f1cd233be7cf',
    'source_tree': 'c220b3b9a513c0e8446fba15f107e84a4d99be35',
    'source_parent': '7152ab8822b6d50307454287baae3fefd4ed4539',
    'adopted_main': 'e634cdad8b9e307252f7b80fc28ae222804b8112',
    'synthetic_tree': '39fe941c0f2fd432d8e95097fb7eb4479fa8b435',
}


def skipped(path: Path) -> bool:
    return any(part in EXCLUDE for part in path.parts)


if sys.argv[1] == 'copy':
    assert not TARGET.exists()
    TARGET.mkdir(parents=True)
    for source in sorted(SOURCE.rglob('*')):
        if not source.is_file() or source.is_symlink():
            continue
        relative = source.relative_to(SOURCE)
        if skipped(relative) or source.read_bytes()[:4] == b'\x7fELF':
            continue
        destination = TARGET / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(source.read_bytes())
    (TARGET / 'archive-p6-repair.py').write_bytes(Path(__file__).read_bytes())
else:
    assert sys.argv[1] == 'verify'

members = []
for path in sorted(TARGET.rglob('*')):
    assert not path.is_symlink()
    if path.is_file() and path != MANIFEST:
        raw = path.read_bytes()
        members.append({
            'path': path.relative_to(TARGET).as_posix(),
            'bytes': len(raw),
            'sha256': sha256(raw).hexdigest(),
        })
report = dict(IDENTITY, files=len(members),
              bytes=sum(m['bytes'] for m in members), members=members)
if sys.argv[1] == 'copy':
    MANIFEST.write_text(json.dumps(report, sort_keys=True, indent=2) + '\n')
else:
    assert json.loads(MANIFEST.read_text()) == report
print('files', report['files'], 'bytes', report['bytes'],
      'manifest_sha256', sha256(MANIFEST.read_bytes()).hexdigest())
