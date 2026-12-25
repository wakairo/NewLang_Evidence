#!/usr/bin/env python3
"""split_main.py IN.jsonl RESULT.tsv OUT.jsonl: the pairs whose safe program measure6.py found refused by a resource limit, with a short main (#2517).

The main of the 'overlap' programs has up to 50 calls and passes the limit of paths, whatever copy_elements does. The calls and the
asserts stay as they are; they move, six calls at a time, to functions part0, part1, ... that main calls. Nothing else changes (the defects stand before main, so their lines stay)."""
import hashlib
import json
import re
import sys


def split(s):
    head, body = s.split('fn main() -> unit {\n')
    lines = body.split('\n')
    end = lines.index(' unit')
    assert lines[end + 1:] == ['}', '']
    calls = re.split(r'\n(?= let v\d+ = )', '\n'.join(lines[:end]))
    parts = [calls[i:i + 6] for i in range(0, len(calls), 6)]
    return (head + ''.join(f'fn part{i}() -> unit {{\n' + '\n'.join(p) + '\n unit\n}\n' for i, p in enumerate(parts))
            + 'fn main() -> unit {\n' + ''.join(f' let p{i} = part{i}();\n' for i in range(len(parts))) + ' unit\n}\n')


if __name__ == '__main__':
    Z = [json.loads(x) for x in open(sys.argv[1])]
    R = {x.split('\t')[0]: x.rstrip('\n').split('\t') for x in open(sys.argv[2])}
    P = {z['pair'] for z in Z if z['expected'] == 'safe' and R[z['id']][6] == 'host'}
    n = 0
    with open(sys.argv[3], 'w') as o:
        for z in Z:
            if z['pair'] in P:
                z['source'] = split(z['source'])
                if z.get('strict'):
                    z['strict'] = split(z['strict'])
                z['sha256'] = hashlib.sha256(z['source'].encode()).hexdigest()
                n += 1
                print(json.dumps(z), file=o)
    print(len(P), 'pairs,', n, 'programs')
