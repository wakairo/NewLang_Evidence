#!/usr/bin/env python3
"""least.py RESULT.json: the least chains that main or a candidate refuses (every shorter chain inside them is accepted), and the chains whose
definition is accepted but which are refused when main calls them."""
import collections
import json
import sys
R = {r['name']: r for r in json.load(open(sys.argv[1])) if r['name'].endswith('/right')}
no = collections.defaultdict(list)
for n, r in R.items():
    c, b, _ = n.split('/'); c = c.split('-')
    shorter = ['-'.join(c[:i] + c[i + 1:]) + f'/{b}/right' for i in range(len(c))] if len(c) > 1 else []
    if r['check'] != 'accepted' and all(R[s]['check'] == 'accepted' for s in shorter): no[len(c)].append((n[:-6], r['check']))
for k in sorted(no): print(f'least refused chains of {k}: {len(no[k])}', *(f'{n} {c}' for n, c in no[k]), sep='\n  ')
bad = [(n[:-6], r['called']) for n, r in R.items() if r.get('called', 'accepted') != 'accepted']
print(f'refused only when called: {len(bad)}', *(f'{n} {c}' for n, c in bad), sep='\n  ')
