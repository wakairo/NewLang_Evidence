#!/usr/bin/env python3
"""usage: compare.py BEFORE.jsonl AFTER.jsonl   (both from run.py): verdicts and times of two compilers"""
import collections, json, sys
a, b = ([json.loads(l) for l in open(f)] for f in sys.argv[1:3])
q = lambda v, p: sorted(v)[min(len(v) - 1, int(p * len(v)))]
assert [(x['set'], x['id']) for x in a] == [(x['set'], x['id']) for x in b]
print(len(a), 'programs; verdicts', collections.Counter((x['ok'], y['ok']) for x, y in zip(a, b)), 'other code', sum(x['code'] != y['code'] for x, y in zip(a, b) if not x['ok'] and not y['ok']))
for name in ['all'] + sorted({x['set'] for x in a}):
    for w, keep in (('both accept', lambda x, y: x['ok'] and y['ok']), ('both refuse', lambda x, y: not x['ok'] and not y['ok']), ('refused, now accepted', lambda x, y: not x['ok'] and y['ok']), ('accepted, now refused', lambda x, y: x['ok'] and not y['ok'])):
        z = [(x, y) for x, y in zip(a, b) if name in ('all', x['set']) and keep(x, y)]
        if z:
            r = [[p[i]['total'] / 2.3179e9 for p in z] for i in (0, 1)]
            print(name, '|', w, len(z), '|', ' -> '.join('sum %.1f med %.4f p95 %.3f p99 %.3f max %.2f' % (sum(v), q(v, .5), q(v, .95), q(v, .99), max(v)) for v in r), '| states', sum(sum(p[0]['states']) for p in z), sum(sum(p[1]['states']) for p in z))
