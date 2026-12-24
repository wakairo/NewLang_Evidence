"""Mistakes that CORE accepts: do they reach undefined behaviour? V's 220 inputs, ASan and UBSan."""
import sys; sys.path.insert(0, sys.argv[1]); sys.argv[1] = sys.argv[2]
import v; from count import f, D, L; from mini import Checker, parse
v.CC = 'gcc'
P = 'let k = input(); let f = list_find(s, h, k);'
S = {'CORE': L.CORE,
 'C3 the user writes a link to the node itself': f(D, 'p.next = some(p); ' + D),
 'C3 the user cuts a link': f(D, 'p.prev = none<Node>@s; ' + D),
 'C4 append with an old head and tail': f('continue s, h2, t2; } else {}\n    if op == 100', 'continue s, h2, t; } else {}\n    if op == 100'),
 'B11 released without unlinking': L.F['S1']}
for n, s in S.items():
    c = Checker(parse(s)); c.check(); print(n, '|', v.runs(c, v.CASES['core'], v.SAN)[0], flush=True)
