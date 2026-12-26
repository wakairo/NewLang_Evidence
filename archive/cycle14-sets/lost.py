#!/usr/bin/env python3
"""lost.py NEWLANGC: the 234 random programs that fb4fdf46 accepted and 926f45df refuses, on lines of their own (#2535, 5).

lost.tsv keeps, for each, whether some argument reaches the last expression of the body, not an early return or a stop (the evaluator says so: 40 do, 194 do not) and the code of 926f45df. Never add these to, or take them from, the programs that are newly accepted."""
import collections
import json
import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
D = os.path.dirname(os.path.abspath(__file__))
if __name__ == '__main__':
    P = [json.loads(x) for x in open(D + '/../cycle13-results/lost.jsonl')]
    K = [x.rstrip('\n').split('\t') for x in open(D + '/lost.tsv')] if os.path.exists(D + '/lost.tsv') else []

    def one(s):
        q = subprocess.run([sys.argv[1], '--check', '/dev/stdin'], input=s, capture_output=True, text=True)
        m = re.search(r'\[([A-Z0-9-]+)\]', q.stderr)
        return 'accepted' if not q.returncode else m[1] if m else 'CRASH'
    with ThreadPoolExecutor(4) as e: R = list(e.map(one, P))
    if not K: print(*R, sep='\n'); sys.exit()
    T = collections.defaultdict(collections.Counter)
    for (i, how, was), r in zip(K, R): T[how]['accepted again' if r == 'accepted' else 'refused, same code' if r == was else 'refused, other code'] += 1
    c = ('accepted again', 'refused, same code', 'refused, other code')
    print('| programs | all | ' + ' | '.join(c) + ' |\n| --- | ---: | ---: | ---: | ---: |')
    for how in ('end', 'no end'): print(f'| {dict(zip(("end", "no end"), ("runs to the end for some argument", "never reaches the end")))[how]} | {sum(T[how].values())} | ' + ' | '.join(str(T[how][x]) for x in c) + ' |')
