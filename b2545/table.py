#!/usr/bin/env python3
"""table.py BASE.jsonl OTHER.jsonl...: times, memory and changed answers of the runs of run.py"""
import json, os, sys
L = lambda f: [json.loads(l) for l in open(f)]
q = lambda v, p: sorted(v)[min(len(v) - 1, int(p * len(v)))]
base = L(sys.argv[1])
print('run | sum p99 max accepted | sum p99 max refused | states 1e9 | hits/lookups | peak KB p50 p99 max | resets | wrong(true) undecided probe_wrong | changed: refused->accepted accepted->refused code/text')
for f in sys.argv[1:]:
    r = L(f)
    assert [x['id'] for x in r] == [x['id'] for x in base]
    c = [' '.join('%.2f' % x for x in (sum(v), q(v, .99), max(v))) for v in ([x['total'] / 2.3179e9 for x in r if x['ok'] == ok] for ok in (True, False))]
    k = [x['c_peak'] / 1024 for x in r]
    print(os.path.basename(f)[:-6], '|', ' | '.join(c), '| %.2f' % (sum(sum(x['states']) for x in r) / 1e9), '| %d/%d' % (sum(x['c_hits'] for x in r), sum(x['c_lookups'] for x in r)), '| %.0f %.0f %.0f' % (q(k, .5), q(k, .99), max(k)),
          '|', sum(x['c_resets'] for x in r), '|', *(sum(x.get('c_' + n, 0) for x in r) for n in ('wrong', 'wrong_true', 'undecided', 'probe_wrong')),
          '|', sum(not b['ok'] and x['ok'] for b, x in zip(base, r)), sum(b['ok'] and not x['ok'] for b, x in zip(base, r)), sum(b['ok'] == x['ok'] and b['err'] != x['err'] for b, x in zip(base, r)))
