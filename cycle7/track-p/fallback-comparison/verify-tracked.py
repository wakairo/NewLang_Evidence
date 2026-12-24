from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
from statistics import median
from subprocess import run
from tempfile import TemporaryDirectory
from time import perf_counter_ns
import csv
import re
import runpy

base = Path('/workspace/scratch/cycle7-p-integrated-return-loop')
compare = Path('/workspace/scratch/cycle7-p-fallback-comparison')
logs = Path(__file__).resolve().parent
keys = ('reference', 'comparison')
executables = dict(zip(keys, (base/'build-gcc/newlangc', compare/'build-gcc/newlangc'), strict=True))
corpus = runpy.run_path(str(base/'ci/minimum/corpus.py'))
expected = corpus['table'](base/'ci/minimum/corpus.tsv')
names = corpus['inputs'](base)
assert set(names) == set(expected) and len(names) == 2399
pattern = re.compile(rb'\[([A-Z0-9-]+)\]')
columns = ('check_rc','check_diag','check_ns','c17_rc','c17_diag','c17_ns','c17_sha256')


def execute(args):
    stamp = perf_counter_ns()
    result = run(args, cwd=base, capture_output=True, timeout=60)
    elapsed = perf_counter_ns() - stamp
    message = pattern.search(result.stderr)
    return result, elapsed, message[1].decode() if message else '-'


def compare_row(item):
    index, name = item
    source = base/name
    want_rc,want_code=expected[name]
    # Alternate which executable sees each source first.
    order = keys if index % 2 == 0 else keys[::-1]
    result = {'source': name, 'source_sha256': sha256(source.read_bytes()).hexdigest(),
              'expected_rc':str(want_rc),'expected_diag':want_code}
    for key in keys:
        result.update({f'{key}_{column}': '' for column in columns})
    for key in order:
        checked, elapsed, code = execute([executables[key], '--check', source])
        assert not checked.stdout, (name, key, checked.stdout)
        result.update({f'{key}_check_rc':str(checked.returncode), f'{key}_check_diag':code, f'{key}_check_ns':str(elapsed)})
    if want_rc == 3:
        return result
    if any(result[f'{key}_check_rc'] != '0' for key in keys):
        return result
    with TemporaryDirectory(prefix='cycle7-fallback-corpus-') as directory:
        for key in order:
            target=Path(directory)/(key+'.c')
            emitted, elapsed, code = execute([executables[key], '--emit-c17-to', target, source])
            assert not emitted.stdout, (name, key, emitted.stdout)
            assert target.is_file() == (emitted.returncode == 0), (name, key, emitted.returncode)
            result.update({f'{key}_c17_rc':str(emitted.returncode), f'{key}_c17_diag':code,
                           f'{key}_c17_ns':str(elapsed),
                           f'{key}_c17_sha256':sha256(target.read_bytes()).hexdigest() if target.exists() else ''})
    return result


with ThreadPoolExecutor(max_workers=1) as pool:
    observed=list(pool.map(compare_row, enumerate(names)))
with (logs/'tracked-pairs.tsv').open('w') as stream:
    writer=csv.DictWriter(stream,fieldnames=list(observed[0]),delimiter='\t')
    writer.writeheader()
    writer.writerows(observed)
stages=('check_rc','check_diag','c17_rc','c17_diag','c17_sha256')
changes=[row for row in observed if any(row[f'reference_{stage}'] != row[f'comparison_{stage}'] for stage in stages)]
with (logs/'tracked-changes.tsv').open('w') as stream:
    writer=csv.DictWriter(stream,fieldnames=list(observed[0]),delimiter='\t')
    writer.writeheader()
    writer.writerows(changes)
check_changes=[row for row in changes if row['reference_check_rc'] != row['comparison_check_rc'] or row['reference_check_diag'] != row['comparison_check_diag']]
new=[row for row in changes if row['reference_c17_rc'] != '0' and row['comparison_c17_rc'] == '0']
lost=[row for row in changes if row['reference_c17_rc'] == '0' and row['comparison_c17_rc'] != '0']
changed_c=[row for row in changes if row['reference_c17_rc'] == row['comparison_c17_rc'] == '0' and row['reference_c17_sha256']!=row['comparison_c17_sha256']]
refused=[row for row in observed if row['expected_rc'] == '3']
print('Frozen tracked rows',len(observed),'CHECK-only expected refusals',len(refused))
print('CHECK changes',len(check_changes),'new C17 successes',len(new),'lost C17 successes',len(lost),'changed C17 among shared successes',len(changed_c))
print('C17 outcomes',Counter((row['reference_c17_rc'],row['comparison_c17_rc']) for row in observed if row['reference_c17_rc']))
print('Loss first diagnostics',Counter(row['comparison_c17_diag'] for row in lost))
for label, subset in (('all CHECK',observed),('paired C17',[row for row in observed if row['reference_c17_ns'] and row['comparison_c17_ns']])):
    measure='check_ns' if label.endswith('CHECK') else 'c17_ns'
    print(label,'median ms',*(round(median(int(row[f'{key}_{measure}']) for row in subset)/1e6,3) for key in keys))
for row in lost:
    print('lost',row['source'],row['comparison_c17_diag'])
for row in changed_c:
    print('changed C17',row['source'])
assert not check_changes and not new
