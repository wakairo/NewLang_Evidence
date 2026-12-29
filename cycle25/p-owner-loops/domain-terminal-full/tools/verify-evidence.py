"""Restore this evidence snapshot and reconcile the original and retry records."""
import csv
import gzip
from hashlib import file_digest
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
from tempfile import TemporaryDirectory


archive = Path(__file__).resolve().parents[1]


def records(path):
    with path.open(newline='') as stream:
        return list(csv.DictReader(stream, delimiter='\t'))


def sha(path):
    with path.open('rb') as stream:
        return file_digest(stream, 'sha256').hexdigest()


def verify_files(root, manifest, excluded=()):
    rows = records(manifest)
    expected = {row['path']: (int(row['size']), row['sha256']) for row in rows}
    observed = {str(path.relative_to(root)): (path.stat().st_size, sha(path))
                for path in root.rglob('*') if path.is_file() and path.name not in excluded}
    assert len(expected) == len(rows) and observed == expected
    return len(rows), sum(size for size, _ in expected.values())


def unpack(source, destination):
    with gzip.open(source, 'rb') as compressed, destination.open('xb') as output:
        shutil.copyfileobj(compressed, output)


def verify_tests(group, registry, output):
    directory = archive / group
    run = [sys.executable, '-B', str(archive / 'tools/check-ctest-receipt.py'),
           str(registry), str(directory / 'ctest.log'), str(output)]
    first = group == 'first-full'
    if not first:
        run += ['--select', (directory / 'selection.regex').read_text().strip()]
    assert subprocess.run(run, check=False).returncode == int(first)
    assert output.read_bytes() == (directory / 'tests.tsv').read_bytes()
    return {row['registration']: (row['test'], row['status']) for row in records(output)}


def main():
    count, size = verify_files(archive, archive / 'members.tsv', ('members.tsv',))
    print(f'Archived: {count} files, {size} bytes')
    with TemporaryDirectory(prefix='cycle25-domain-evidence-') as name:
        restore = Path(name)
        with tarfile.open(archive / 'previous-run-fixed-output.tar.gz', 'r:gz') as compressed:
            compressed.extractall(restore, filter='data')
        old = restore / 'previous-run-fixed-output'
        old_count, old_size = verify_files(old, archive / 'previous-run-fixed-output.tsv')
        assert {path.name for path in old.iterdir()} == {
            row['old_directory'] for row in records(archive / 'first-full/first-run-failures.tsv')
            if row['kind'] == 'stale-output'
        }
        print(f'Old output restored: {old_count} files, {old_size} bytes across 10 directories')

        binary = restore / 'newlangc'
        unpack(archive / 'newlangc.gz', binary)
        assert sha(binary) == (archive / 'compiler.sha256').read_text().split()[0]
        binary.chmod(0o700)
        print(subprocess.check_output([binary, '--version'], text=True).strip(), sha(binary))

        registry = restore / 'registry.json'
        unpack(archive / 'registry.json.gz', registry)
        hashes = [line.split()[0] for line in (archive / 'registry-equivalence.sha256').read_text().splitlines()]
        assert hashes == [sha(registry)] * 3
        first = verify_tests('first-full', registry, restore / 'first.tsv')
        timeout = verify_tests('retry-timeout', registry, restore / 'timeout.tsv')
        stale = verify_tests('retry-stale-output', registry, restore / 'stale.tsv')
        assert len(first) == 1478 and len(timeout) == 1 and len(stale) == 10
        assert timeout.keys().isdisjoint(stale.keys())
        failed = {index: name for index, (name, state) in first.items() if state != 'Passed'}
        assert failed == {index: name for index, (name, status) in (timeout | stale).items()
                          if status == 'Passed'}
        assert (archive / 'first-full/corpus.log').read_text() == 'CLI exit and first diagnostic: 3041 inputs passed\n'
        print('Registry stable, 1467 first-pass + 10 environment retries + 1 timeout retry')


if __name__ == '__main__':
    main()
