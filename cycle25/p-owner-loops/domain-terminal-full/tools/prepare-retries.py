"""Preserve original results and quarantine only confirmed preflight collisions."""
import csv
from datetime import datetime
import gzip
import json
from pathlib import Path
import re


records = Path(__file__).resolve().parent
build = Path('/workspace/scratch/cycle25-p2-integration-full-build')
first_start = datetime.fromisoformat('2026-12-29T16:05:05+00:00').timestamp()


def rows(path):
    with path.open(newline='') as stream:
        return list(csv.DictReader(stream, delimiter='\t'))


def main():
    status = json.loads((records / 'ctest-status.json').read_text())
    assert status['exit'] == 8 and not status['stopped_for_disk']
    assert 'ctest\t8' in (records / 'exits.tsv').read_text().splitlines()
    full = rows(records / 'tests.tsv')
    first = rows(records / 'first-run-failures.tsv')
    assert len(full) == 1478
    assert {(row['registration'], row['test']) for row in full if row['status'] != 'Passed'} == {
        (row['id'], row['name']) for row in first
    }
    with gzip.open(records / 'LastTest.log.gz', 'rb') as raw:
        assert raw.read()

    registry = json.loads((records / 'registry.json').read_text())['tests']
    preflight = {row['id']: row for row in rows(records / 'known-fixed-directory-preflight.tsv')}
    quarantine = records / 'previous-run-fixed-output'
    moves = []
    groups = {'stale-output': [], 'timeout': []}
    for row in first:
        name, kind = row['name'], row['kind']
        initial = (records / f'initial-{name}.log').read_text()
        assert name in initial and kind in groups
        groups[kind].append(name)
        if kind == 'timeout':
            continue
        old = build / row['old_directory']
        before = preflight[row['id']]
        registration = registry[int(row['id']) - 1]
        assert (before['test'], before['directory']) == (name, old.name)
        assert registration['name'] == name and str(old) in registration['command']
        assert old.parent == build and old.is_dir() and not old.is_symlink()
        assert old.stat().st_mtime < first_start
        assert 'FileExistsError' in initial and str(old) in initial
        destination = quarantine / old.name
        assert not destination.exists()
        moves.append((name, old, destination))

    quarantine.mkdir(exist_ok=False)
    with (records / 'quarantined-output.tsv').open('x', newline='') as stream:
        writer = csv.writer(stream, delimiter='\t', lineterminator='\n')
        writer.writerow(('test', 'previous_path', 'preserved_path', 'st_ctime_ns', 'st_mtime_ns'))
        for name, old, destination in moves:
            stat = old.stat()
            old.rename(destination)
            assert destination.stat().st_ino == stat.st_ino
            writer.writerow((name, old, destination, stat.st_ctime_ns, stat.st_mtime_ns))
            stream.flush()

    for kind, names in groups.items():
        if names:
            folder = records / f'retry-{kind}'
            folder.mkdir(exist_ok=False)
            (folder / 'selection.regex').write_text('^(' + '|'.join(map(re.escape, names)) + ')$\n')


if __name__ == '__main__':
    main()
