"""期待値の作成。Cのコードを使わず、Pythonの列で契約を実行する。python3 -I model.py OUT_DIR"""
import json, pathlib, random, sys
def run(ops, fail):
    act, idle, kept, n, out, tr = [], [], None, 0, [], []   # 要素は (確保番号, key)
    def show(c, l): out.append(' '.join([c, *(str(k) for _, k in l), '|', *(str(k) for _, k in reversed(l))]))
    def first(k): return next((x for x in act if x[1] == k), None)
    def free(l, x):
        nonlocal kept
        l.remove(x); tr.append(f'F{x[0]}'); kept = None if kept == x else kept
    for o in ops:
        c, k = o[0], (int(o[1:]) if len(o) > 1 and ',' not in o else None)
        if c == 'a':
            n += 1; ok = n not in fail; tr.append(('A' if ok else 'N') + str(n)); out.append(f'a {int(ok)}')
            if ok: act.append((n, k))
        elif c in 'dmh':
            x = first(k); out.append(f'{c} {int(x is not None)}')
            if c == 'h': kept = x
            elif x and c == 'd': free(act, x)
            elif x: act.remove(x); idle.append(x)
        elif c == 'x':
            out.append(f'x {int(kept is not None)}')
            if kept: free(act if kept in act else idle, kept)
        elif c == 'r':
            xs = [x for x in act if x[1] == k]; out.append(f'r {len(xs)}')
            for x in xs: free(act, x)
        elif c == 'g':
            x = max(act, key=lambda y: y[1], default=None); out.append(f'g {x[1] if x else -1}')
            if x: free(act, x)
        elif c == 'n': out.append(f'n {sum(x[1] == k for x in act)}')
        elif c == 'i':
            k, j = map(int, o[1:].split(',')); x = first(k); ok = False
            if x: n += 1; ok = n not in fail; tr.append(('A' if ok else 'N') + str(n))
            out.append(f'i {int(ok)}')
            if ok: act.insert(act.index(x) + 1, (n, j))
        elif c == 'c':
            for x in list(act): free(act, x)
            out.append('c')
        elif c == 'p': show('p', act)
        elif c == 'q': show('q', idle)
    for l in (act, idle):
        for x in list(l): free(l, x)
    return out, tr
A = lambda *k: [f'a{x}' for x in k]
CORE = {
 'zero': ([], []), 'zero_ops': (['p', 'd1', 'r1', 'c', 'p'], []), 'one_clear': (A(1) + ['p'], []), 'one_remove': (A(1) + ['d1', 'p', 'a2', 'p'], []),
 'remove_head': (A(1, 2, 3) + ['d1', 'p'], []), 'remove_middle': (A(1, 2, 3) + ['d2', 'p'], []), 'remove_tail': (A(1, 2, 3) + ['d3', 'p', 'a4', 'p'], []),
 'remove_absent': (A(1, 2) + ['d9', 'p'], []), 'remove_twice_same_key': (A(1, 2) + ['d1', 'd1', 'p'], []), 'duplicates': (A(5, 1, 5, 5, 2, 5) + ['d5', 'p', 'r5', 'p'], []),
 'remove_all_every': (A(7, 7, 7) + ['r7', 'p', 'a1', 'p'], []), 'remove_all_none': (A(1, 2) + ['r9', 'p'], []), 'clear_and_reuse': (A(1, 2, 3) + ['c', 'p', 'a4', 'p'], []),
 'fail_first': (A(1) + ['p'], [1]), 'fail_middle': (A(1, 2, 3) + ['p', 'd3', 'p'], [2]), 'fail_last': (A(1, 2, 3) + ['p', 'd2', 'p'], [3]), 'fail_all': (A(1, 2, 3) + ['p'], [1, 2, 3]),
 'fail_then_retry': (A(1, 2) + ['a3', 'a3', 'p', 'r3', 'p'], [3]), 'leave_at_end': (A(1, 2, 3) + ['d2'], [])}
EXT = {'move_middle': (A(1, 2, 3) + ['m2', 'p', 'q'], []), 'move_only': (A(1) + ['m1', 'p', 'q', 'a2', 'p'], []), 'keep_remove': (A(1, 2, 3) + ['h2', 'x', 'x', 'p'], []),
 'keep_then_deleted': (A(1, 2) + ['h1', 'd1', 'x', 'p'], []), 'keep_then_moved': (A(1, 2) + ['h1', 'm1', 'x', 'p', 'q'], []), 'keep_other_deleted': (A(1, 2, 3) + ['h2', 'd1', 'd3', 'x', 'p'], []), 'both_left': (A(1, 2, 3) + ['m1', 'm3', 'p', 'q'], [])}
rng = random.Random(2480)
def rnd(kinds, size): return [c + (str(rng.randrange(6)) if c in 'adrmh' else '') for c in rng.choices(*zip(*kinds.items()), k=size)] + ['p'] + (['q'] if 'q' in kinds else [])
for i in range(200):
    CORE[f'random{i:03}'] = (rnd({'a': 6, 'd': 3, 'r': 1, 'p': 2, 'c': .3}, rng.randrange(1, 40)), sorted(rng.sample(range(1, 12), rng.choice([0, 0, 1, 3]))))
    EXT[f'random{i:03}'] = (rnd({'a': 6, 'd': 2, 'm': 3, 'h': 2, 'x': 2, 'p': 1, 'q': 1}, rng.randrange(1, 40)), sorted(rng.sample(range(1, 12), rng.choice([0, 0, 1, 3]))))
CORE['many'] = ([f'a{i % 251}' for i in range(5000)] + ['r7', 'd250', 'd0'] + [f'd{i}' for i in range(1, 200)] + ['p'], [1000, 4999])
CH1 = {'max_of_none': (['g', 'p'], []), 'max_head': (A(3, 1, 2) + ['g', 'p'], []), 'max_middle': (A(1, 3, 2) + ['g', 'p'], []), 'max_tail': (A(1, 2, 3) + ['g', 'p', 'a4', 'p'], []), 'max_tie_first': (A(3, 1, 3) + ['g', 'p'], []), 'max_until_empty': (A(2, 1) + ['g', 'g', 'g', 'a1', 'p'], [])}
CH2 = {'count_none': (['n1'], []), 'count_some': (A(1, 2, 1) + ['n1', 'n2', 'n9', 'p'], [])}
CH3 = {'insert_absent': (A(1) + ['i9,5', 'p'], []), 'insert_middle': (A(1, 2) + ['i1,5', 'p', 'd5', 'p'], []), 'insert_tail': (A(1, 2) + ['i2,5', 'p', 'a6', 'p'], []), 'insert_fail': (A(1, 2) + ['i1,5', 'p', 'i1,5', 'p'], [3])}
for i in range(100):
    fl = sorted(rng.sample(range(1, 12), rng.choice([0, 1])))
    CH1[f'random{i:03}'] = (rnd({'a': 6, 'd': 2, 'g': 2, 'r': 1, 'p': 2}, rng.randrange(1, 30)), fl); CH2[f'random{i:03}'] = ([o + str(rng.randrange(6)) if o == 'n' else o for o in rnd({'a': 6, 'd': 2, 'n': 3, 'p': 1}, rng.randrange(1, 30))], fl)
    CH3[f'random{i:03}'] = ([f'i{rng.randrange(6)},{rng.randrange(6)}' if o == 'i' else o for o in rnd({'a': 4, 'd': 2, 'i': 3, 'p': 2}, rng.randrange(1, 30))], fl)
for name, S in (('cases-change1', CH1), ('cases-change2', CH2), ('cases-change3', CH3), ('cases-core', CORE), ('cases-ext', EXT)):
    with open(pathlib.Path(sys.argv[1]) / f'{name}.jsonl', 'w') as f:
        for k, (ops, fail) in S.items():
            out, tr = run(ops, set(fail)); f.write(json.dumps({'name': k, 'ops': ops, 'fail': fail, 'out': out, 'trace': tr}, separators=(',', ':')) + '\n')
