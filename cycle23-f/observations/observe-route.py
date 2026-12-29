"""Record coverage with unmodified baseline source, separately from the Release run."""
import gzip
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
import sys

root = Path(sys.argv[1]).resolve()
out = Path(sys.argv[2]).resolve()
out.mkdir()
cases = Path(sys.argv[3]).resolve()
observer = root / 'observer'
raw = observer / 'semantic_check.gcda'
cc = observer / 'newlangc-observer'
coverage = out / 'semantic_check.gcov.json.gz'
anchors = {
    'prescan_test': 23426, 'prescan_skip': 23427, 'summary_create': 23430,
    'gate_early_refusal': 23452, 'gate_rollback': 23459, 'rollback_reset': 23461,
    'summary_marks_checked': 23469, 'summary_retained': 23481,
    'ordinary_check_definition': 24887, 'audit_collect_body': 23405,
    'shape_or': 16378, 'set_summary_specialized': 16382,
    'stutter_dispatch': 16390, 'current_dispatch': 16392, 'linear_dispatch': 16394,
    'ordinary_loop': 16396,
}
symbols = {'decide_by_summaries', 'collect_summaries', 'may_specialize',
           'source_loop', 'try_definition', 'told_body', 'told_effects'}
names = {'semantic_check.c', 'told_call_internal.h'}
results = {}
for source in sorted((cases / 'loops').glob('*.nl')):
    results[source.stem] = {}
    for mode in ('check', 'emit', 'audit'):
        raw.unlink(missing_ok=True)
        generated = out / 'scratch.c'
        args = {'check':['--check'], 'emit':['--emit-c17-to',generated],
                'audit':['--audit-summaries']}[mode]
        run = subprocess.run([cc, *args, source], capture_output=True, timeout=60)
        (out / f'{source.stem}-{mode}.stderr').write_bytes(run.stderr)
        assert raw.is_file(), (source, mode, run.returncode)
        subprocess.run(['gcov-14', '-j', '-b', '-c', str(observer / 'semantic_check.gcno')],
                       cwd=out, check=True, capture_output=True)
        with gzip.open(coverage, 'rt') as data:
            report = json.load(data)
        coverage.unlink()
        c_digest = sha256(generated.read_bytes()).hexdigest() if generated.exists() else None
        generated.unlink(missing_ok=True)
        files = {Path(f['file']).name:f for f in report['files']
                 if Path(f['file']).name in names}
        lines = {x['line_number']: x for x in files['semantic_check.c']['lines']}
        counts = {label: {'count': lines[number]['count'],
                          'branches': lines[number]['branches']}
                  for label,number in anchors.items()}
        calls = {v['name']: v['execution_count'] for f in files.values()
                 for v in f['functions'] if v['name'] in symbols}
        diagnostics = re.findall(rb'(?:error|warning|note)(?:\([^)]*\))?\[([A-Z0-9-]+)\]',run.stderr)
        result = {'exit':run.returncode,'diagnostics':[b.decode() for b in diagnostics],
                  'lines':counts,'functions':calls,'generated_sha256':c_digest}
        results[source.stem][mode] = result
        print(source.stem,mode,run.returncode, {k:v['count'] for k,v in counts.items()}, flush=True)
(out / 'coverage.json').write_text(json.dumps(dict(anchors=anchors, results=results),indent=2)+'\n')
