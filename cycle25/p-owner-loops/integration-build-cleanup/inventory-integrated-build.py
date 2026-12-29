"""List only outputs named in the archived run's CMake linker recipes."""
from collections import Counter
import csv
from pathlib import Path
import shlex
import stat
import sys


root = Path('/workspace/scratch/cycle25-p2-integration-full-build')


def select(outputs, value, kind):
    path = Path(value)
    if kind == 'object':
        if len(path.parts) < 3 or path.parts[0] != 'CMakeFiles' or path.suffix != '.o':
            return
    elif len(path.parts) != 1:
        return
    assert not path.is_absolute() and '..' not in path.parts
    previous = outputs.setdefault(path, kind)
    assert previous == kind


def main():
    manifest = Path(sys.argv[1])
    assert root.resolve() == root and (root / 'CMakeCache.txt').is_file()
    outputs = {}
    for recipe in sorted(root.glob('CMakeFiles/*.dir/link.txt')):
        for line in recipe.read_text().splitlines():
            argv = shlex.split(line)
            if '-o' in argv:
                select(outputs, argv[argv.index('-o') + 1], 'executable')
            elif len(argv) > 2 and Path(argv[0]).name == 'ar' and argv[1] == 'qc':
                select(outputs, argv[2], 'archive')
            for argument in argv:
                if argument.startswith('CMakeFiles/') and argument.endswith('.o'):
                    select(outputs, argument, 'object')

    counts = Counter()
    with manifest.open('x', newline='') as stream:
        writer = csv.writer(stream, delimiter='\t', lineterminator='\n')
        writer.writerow(('path', 'kind', 'bytes', 'allocated_bytes', 'inode', 'mtime_ns'))
        for path, kind in sorted(outputs.items()):
            candidate = root / path
            if not candidate.exists():
                continue
            file = candidate.lstat()
            assert candidate.resolve() == candidate and stat.S_ISREG(file.st_mode) and file.st_nlink == 1
            with candidate.open('rb') as source:
                if kind == 'archive':
                    assert source.read(8) in (b'!<arch>\n', b'!<thin>\n')
                else:
                    assert source.read(4) == b'\x7fELF'
            writer.writerow((path, kind, file.st_size, file.st_blocks * 512, file.st_ino, file.st_mtime_ns))
            counts[kind] += 1
    print(dict(counts))


if __name__ == '__main__':
    main()
