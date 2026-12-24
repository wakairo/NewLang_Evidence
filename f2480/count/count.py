"""Black-box count aid for #2480: V's 28 conditions, each broken once in B's CORE (S3)."""
import sys; sys.path.insert(0, sys.argv[1])
from mini import *; import vlist as L
def f(a, b, src=L.CORE, n=1):
    assert src.count(a) == n, (src.count(a), a); return src.replace(a, b)
D = '''let (s2, h2, t2, nx, ok) = list_remove(s, h, t, p); out 1100; out 1; out 1010; continue s2, h2, t2; } } } else {}'''
RM = 'take p as (k, a, b), g { free g; return S, h, t, b, 1; } else { return S, head, tail, none<Node>@S, 0; }'
AP = 'let p = init(g, D, key, tail, none<Node>@D);'
OTHER = f('  domain D;\n', '  domain D; domain E;\n', f('  finalize s2;', '  finalize s2; finalize E;'))
cases = [
 ('C1 use a list before it is set up', f('(s = D, h = none<Node>@D,', '(s = D, h = h0,')),
 ('C2 use the set after it ended', f('  finalize s2;', '  finalize s2; print_list(s2, h2, t2);')),
 ('C4 use an old copy of head after a removal', f(D, D.replace('continue s2, h2, t2;', 'print_list(s2, h, t2); continue s2, h2, t2;'))),
 ('C5 use a find result without the none test', f('let f = list_find(s, h, k);', 'let f = list_find(s, h, k); out f.key;')),
 ('C6 pass none to list_remove', f('let f = list_find(s, h, k);', 'let f = list_find(s, h, k); let (s9, h9, t9, n9, o9) = list_remove(s, h, t, none<Node>@s);')),
 ('C7 pass a released node', f(D, D.replace('out 1100;', 'let (s3, h3, t3, n3, o3) = list_remove(s2, h2, t2, p); out 1100;'))),
 ('C8 pass a node of another set', f('let (s2, h2, t2, nx, ok) = list_remove(s, h, t, p); out 1100;', 'let (s2, h2, t2, nx, ok) = list_remove(E, none<Node>@E, none<Node>@E, p); out 1100;', OTHER)),
 ('C9 read a node after list_remove', f(D, D.replace('out 1100;', 'out p.key; out 1100;'))),
 ('C10 read a node after list_remove_all', f('let (s2, h2, t2, n) = list_remove_all(s, h, t, k);', 'let q = list_find(s, h, k); let (s2, h2, t2, n) = list_remove_all(s, h, t, k); match q { none {} some(z) { out z.key; } }')),
 ('C11 read a node after list_clear', f('let (s2, h2, t2) = list_clear(s, h, t); out 1099;', 'let q = h; let (s2, h2, t2) = list_clear(s, h, t); match q { none {} some(z) { out z.key; } } out 1099;')),
 ('extra: use a link without the none test', f('out p.key; continue p.next; } } }\n  out 1124;', 'let q = p.next; out q.key; continue p.next; } } }\n  out 1124;')),
 ('extra: the user frees a node directly', f(D, 'free p; ' + D)),
 ('B7 use a failed allocation', L.F['A1']),
 ('B8 leave a field unset', f(AP, 'let p = init(g, D, key, tail);')),
 ('B10 free twice', L.F['D1']),
 ('B10 take and never free', f(RM, RM.replace('free g; ', ''))),
 ('B11 a neighbour still points at the node (runtime)', L.F['S1']),
 ('B13 read next after the release', L.F['U1']),
 ('B14 keep a next that was not returned', f('let (s2, h2, t2, nx, ok) = list_remove(s, h, t, p);\n        if ok == 1 { continue s2, h2, t2, nx,', 'let old = p.next; let (s2, h2, t2, nx, ok) = list_remove(s, h, t, p);\n        if ok == 1 { continue s2, h2, t2, old,')),
 ('B15 read next after the release in clear', L.F['U2']),
 ('B17 keep head after clear', L.F['U4']),
]
if __name__ != '__main__': cases = []
else: print('CORE:', check(L.CORE))
for n, s in cases:
    try: r = check(s)
    except Syntax as e: r = 'cannot be written: ' + str(e)
    print(n, '|', str(r)[:150])
for n in ('change1', 'change2', 'change3') if __name__ == '__main__' else (): print(n, '|', check(L.CH[n]))
