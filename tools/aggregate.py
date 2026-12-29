import json
from collections import Counter
from pathlib import Path

def extract(path):
    entries = {}
    for line in Path(path).read_text().splitlines():
        row = json.loads(line)
        entries.setdefault(row['variant'], {})[row['subject']] = row
    return entries

def verdict(row):
    return row['exit'], row['diagnostic']

stock = extract('stock.jsonl')
probe = extract('probe.jsonl')
emit = extract('emit-public.jsonl')
original = stock['base-stock']
all_variants = dict(stock, **probe, **{k+'-emit': v for k,v in emit.items()})
measures = {}
for variant, group in all_variants.items():
    assert set(group) == set(original) and len(group) == 550
    row = {'exits': Counter(item['exit'] for item in group.values()),
           'same_as_base_check': sum(verdict(item) == verdict(original[key]) for key,item in group.items()),
           'wall_seconds': round(sum(item['wall_seconds'] for item in group.values()),3),
           'max_rss_kib': max(item['peak_rss_kib'] for item in group.values())}
    if variant.endswith('-probe'):
        counts = Counter()
        big = 0
        for key, item in group.items():
            if item['expected_exit'] or item['exit']:
                continue
            definitions = item['definitions']
            if item['specialized'] or len(definitions) < item['expected_definitions']:
                counts['excluded'] += 1
                continue
            enough = all(kind != 'needs-body' for _, kind, _ in definitions)
            counts['summary_program'] += enough
            big += enough and '/cycle21-r-originals:' in key
            counts.update(kind for _,kind,_ in definitions)
        row['counts'] = counts
        row['larger_summary_programs'] = big
    if variant.endswith('-emit'):
        row['outputs_preserved'] = sum(item['sentinel_preserved'] is True for item in group.values())
    measures[variant] = row

measures['emit_pairs'] = {
    'different_verdicts': [key for key,a in emit['base'].items() if verdict(a) != verdict(emit['head'][key])],
    'different_c_hashes_on_both_successes': [key for key,a in emit['base'].items()
        if not a['exit'] and not emit['head'][key]['exit'] and a['output_sha256'] != emit['head'][key]['output_sha256']],
    'check_emit_differences': {side: [[key,*verdict(item),*verdict(original[key])] for key,item in group.items()
        if verdict(item) != verdict(original[key])] for side, group in emit.items()},
}
for label in ('local', 'prior', 'split', 'exact', 'guard'):
    measures[label] = {}
    for side in ('base','head'):
        path = Path(f'{label}-{side}/matrix.json')
        if not path.exists():
            continue
        group = json.loads(path.read_text())
        summaries = []
        for item in group.values():
            summary = item['audit']['summary'] or {}
            summaries.append(summary)
        native = [run for item in group.values() for run in item.get('native',{}).values()]
        measures[label][side] = {'check_exit': Counter(item['check']['exit'] for item in group.values()),
                                 'emit_exit': Counter(item['emit']['exit'] for item in group.values()),
                                 'negative_outputs_preserved': sum(item.get('existing_output_preserved') and
                                    item.get('absent_output_preserved') for item in group.values() if item['emit']['exit']),
                                 'native_total':len(native),
                                 'native_matched':sum(run['exit']==0 and run.get('trace_match',True) for run in native),
                                 'audit_wrong':sum(sum(s.get('wrong',{}).values()) for s in summaries)}
Path('aggregate.json').write_text(json.dumps(measures,indent=2)+'\n')
