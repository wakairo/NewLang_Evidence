"""Measure frozen CHECK inputs with alternated processes and record ru_maxrss."""
from pathlib import Path
import re
import statistics
import subprocess
import sys

lab, newer, out = map(Path, sys.argv[1:])
out.mkdir()
compilers = {'baseline': lab / 'build-base/newlangc', 'candidate': newer}
programs = sorted((lab / 'base-scale').glob('*.nl'))
measure = lab / 'measure-process'
rows = {(name, source.stem): [] for name in compilers for source in programs}
with (out / 'raw.tsv').open('w') as raw:
    print('case\tversion\trun\texit\tdiagnostic\twall_us\tuser_us\tsys_us\tmax_rss_kib', file=raw)
    for run in range(1, 8):
        order = 1 if run % 2 else -1
        for source in programs[::order]:
            for version in list(compilers)[::order]:
                process = subprocess.run([measure, compilers[version], '--check', source],
                                         capture_output=True, text=True, timeout=60)
                match = re.search(r'^@measurement\t(\d+\t\d+\t\d+\t\d+)$', process.stderr, re.M)
                code = re.search(r'error\([^\n]+?\)\[([A-Z0-9-]+)\]', process.stderr)
                if not match or process.returncode not in (0, 3):
                    raise RuntimeError(process.stderr)
                (out / f'{source.stem}.{version}.{run}.stderr').write_text(process.stderr)
                diagnostic = code[1] if code else '-'
                print(source.stem, version, run, process.returncode, diagnostic, match[1], sep='\t', file=raw)
                rows[version, source.stem].append((process.returncode, diagnostic, *map(int, match[1].split('\t'))))
print('case\tversion\texit\tdiagnostic\tmedian_wall_us\tmedian_user_us\tmedian_sys_us\tmedian_max_rss_kib\tmax_rss_kib')
for version, name in sorted(rows, key=lambda pair: (pair[1], pair[0])):
    values = rows[version, name]
    if len({value[:2] for value in values}) != 1:
        raise SystemExit(f'{version} {name}: unstable observation')
    print(name, version, *values[0][:2], *(int(statistics.median(row[j] for row in values))
                                          for j in range(2, 6)), max(row[5] for row in values), sep='\t')
