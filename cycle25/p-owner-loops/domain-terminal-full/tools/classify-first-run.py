"""Keep each original failure and identify setup collisions in this build."""
import csv
import json
from pathlib import Path
import re
import sys

records=Path(__file__).resolve().parent
build=Path('/workspace/scratch/cycle25-p2-integration-full-build')
registry=json.loads((records/'registry.json').read_text())['tests']
raw=(records/'ctest.log').read_text()
progress=re.compile(r'^\s*\d+/1478 Test\s+#\s*(\d+):\s+(\S+)\s+\.+\s*([^\n]*)$',re.M)
next_start=re.compile(r'^\s*Start\s+\d+:',re.M)
file_exists=re.compile(r"FileExistsError: \[Errno 17\] File exists: '([^']+)'",re.M)
rows=[]
for item in progress.finditer(raw):
    number,name,status=item.groups()
    if 'Passed' in status:
        continue
    boundaries=[later.start() for later in (next_start.search(raw,item.end()),
                                          progress.search(raw,item.end())) if later]
    if not boundaries and not (records/'exits.tsv').exists():
        continue
    observed=raw[item.start():min(boundaries,default=len(raw))]
    path=records/f'initial-{name}.log'
    if not path.exists():
        path.write_text(observed.lstrip('\n').rstrip()+'\n')
    directory=''
    existing=file_exists.search(observed)
    if '***Timeout' in status:
        kind='timeout'
    elif existing:
        path=Path(existing.group(1))
        assert path.parent==build and str(path) in registry[int(number)-1]['command']
        directory=path.name
        kind='stale-output'
    else:
        kind='unclassified'
    rows.append((number,name,kind,directory,status.strip()))
if len(sys.argv)>1 and sys.argv[1]=='--final':
    assert len(progress.findall(raw))==len(registry)==1478
    with (records/'first-run-failures.tsv').open('w',newline='') as output:
        writer=csv.writer(output,delimiter='\t',lineterminator='\n')
        writer.writerow(('id','name','kind','old_directory','status'))
        writer.writerows(rows)
for row in rows: print(*row,sep='\t')
