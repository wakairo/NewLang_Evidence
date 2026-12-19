import hashlib
import json
from pathlib import Path
import re
import shutil
import sys

root = Path(__file__).resolve().parent
RECORDS = {
    'local', 'named-base', 'named-v1', 'qualified-v1', 'required-compare', 'clang-p1217', 'review-observations',
}
TEXT = {'.nl', '.c', '.h', '.stdout', '.stderr', '.txt', '.json', '.log',
        '.status', '.exit', '.xml', '.diff', '.py', '.md', '.tsv', '.out', '.err', '.names'}
LOG_KEYS = re.compile(rb'gh[pousr]_[A-Za-z0-9]{30,}|[?&](?:sig|token)=[^\s]+')


def files_at(directory):
    return [path for path in sorted(directory.rglob('*')) if path.is_file()]


def manifest(directory):
    return {
        path.relative_to(directory).as_posix(): {
            'bytes': path.stat().st_size,
            'sha256': hashlib.sha256(path.read_bytes()).hexdigest(),
        } for path in files_at(directory) if path.name != 'MANIFEST.json'
    }


def stage(destination):
    assert not destination.exists()
    destination.mkdir()
    selected = [path for path in root.iterdir() if path.is_file()]
    for name in RECORDS:
        selected.extend(files_at(root / name))
    for path in sorted(selected):
        if path.suffix not in TEXT or 'download' in path.name:
            continue
        assert not path.is_symlink(), path
        data = path.read_bytes()
        if b'\0' in data and not path.suffix in {'.stdout', '.c'}:
            raise ValueError(path)
        if LOG_KEYS.search(data):
            raise ValueError(path)
        out = destination / path.relative_to(root)
        out.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, out)
    rows = manifest(destination)
    (destination / 'MANIFEST.json').write_text(json.dumps(rows, indent=2) + '\n')
    print(f'{len(rows)} members, {sum(one["bytes"] for one in rows.values())} bytes')


def verify(destination, expected):
    payload = (destination / 'MANIFEST.json').read_bytes()
    assert payload == expected.read_bytes()
    recorded = json.loads(payload)
    assert recorded == manifest(destination)
    assert not any(path.is_symlink() for path in destination.rglob('*'))
    print(f'{len(recorded)} members, {sum(one["bytes"] for one in recorded.values())} bytes, '
          f'MANIFEST SHA-256 {hashlib.sha256(payload).hexdigest()}')

if sys.argv[1] == 'stage':
    stage(Path(sys.argv[2]))
else:
    verify(Path(sys.argv[2]), Path(sys.argv[3]))
