"""Observe the frozen public inventory and exact first diagnostics at each entrance."""
import csv
from hashlib import sha256
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import os
import re
import subprocess
import sys

compiler, sources, table, out = (Path(a).resolve() for a in sys.argv[1:])
out.mkdir()
diagnostic = re.compile(rb'error(?:\([^\n]*?\))?\[([^\]\n]+)\]')
with table.open() as file:
    records = list(csv.DictReader(file,delimiter='\t'))

def measure(row):
    source = sources / row['source']
    assert sha256(source.read_bytes()).hexdigest() == row['sha256']
    folder = out / row['source'].removesuffix('.nl')
    folder.mkdir(parents=True)
    prefix = folder / 'unit'
    files = [prefix.with_suffix('.c')]
    if row['entry'] == '--emit-c-library':
        files.append(prefix.with_suffix('.h'))
    sentinel = b'F32 output sentinel\n'
    for file in files: file.write_bytes(sentinel)
    before = {f:f.stat() for f in files}
    def run(label, argv):
        p = subprocess.run([compiler, *argv, source],env=dict(os.environ,LC_ALL='C'),
                           capture_output=True,timeout=50)
        (folder/(label+'.stdout')).write_bytes(p.stdout)
        (folder/(label+'.stderr')).write_bytes(p.stderr)
        m=diagnostic.search(p.stderr)
        return p.returncode,m[1].decode() if m else '-',p.stdout
    check=run('check',['--check'])
    emit=run('emit',[row['entry'],prefix if len(files)==2 else files[0]])
    kept='-'
    if emit[0]:
        missing=folder/'missing'
        again=run('absent',[row['entry'], missing if len(files)==2 else missing.with_suffix('.c')])
        kept=(again[:2]==emit[:2] and not emit[2] and not again[2] and
              all(f.read_bytes()==sentinel and before[f].st_ino==f.stat().st_ino and
                  before[f].st_mtime_ns==f.stat().st_mtime_ns for f in files) and
              not missing.with_suffix('.c').exists() and not missing.with_suffix('.h').exists())
        assert kept, row
    return row['source'],row['sha256'],*check[:2],row['entry'],*emit[:2],kept

print('source\tsha256\tcheck\tcheck_code\tentry\temit\temit_code\tprotected')
with ThreadPoolExecutor(max_workers=3) as pool:
    for row in pool.map(measure,records):
        print(*row,sep='\t',flush=True)
