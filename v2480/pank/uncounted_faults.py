"""数えない版へ入れる誤り。結果を見る前にcommitした（493c9f48）。A2だけは、後から設計に厳しい側へ直した（UNCOUNTED.md の4節）。規則は UNCOUNTED.md の2節。"""
from uncounted_src import CORE
def f(*ps, src=CORE):
    for a, b in ps: assert src.count(a) == 1, (src.count(a), a); src = src.replace(a, b)
    return src
TAKE = 'take x as (k, a, b), g { free g; return S; }'
PREV = '  match p { none {} some(q) { q.next = n; } }\n'; NEXT = '  match n { none {} some(q) { q.prev = p; } }\n'
CLEAR = 'let (t, ok) = list_remove(s, head, tail, x); if ok == 1 { continue t; } else { break t; }'
DEL = 'let (t, ok) = list_remove(s, head, tail, p); out 1100; out 1;'
ALL = 'if ok == 1 { continue t, nx, n + 1; }'
END = '  let t = list_clear(s, head, tail);\n  return t;\n'
# 番人の無いCで「先頭／末尾を外した時だけ直し忘れる」にあたる：隣が番人の時だけ、その側を書かない
FIRST = '  match p { none {} some(q) { match q.prev { none {} some(z) { q.next = n; } } } }\n'
LAST = '  match n { none {} some(q) { match q.next { none {} some(z) { q.prev = p; } } } }\n'
MID = '  match n { none {} some(q) { match q.next { none { q.prev = p; } some(z) {} } } }\n'
U4 = ('fn list_clear(S: set, head: ptr<Node>@S, tail: ptr<Node>@S) -> (own S) {\n  let s = loop (s = S) { match head.next { none { break s; } some(x) {\n    ' + CLEAR + ' } } }\n  return s;\n}',
   '''fn list_clear(S: set, head: ptr<Node>@S, tail: ptr<Node>@S) -> (own S) {
  let s = loop (s = S, cur = head.next) { match cur { none { break s; } some(x) {
    if same(x, head) { break s; } else {}
    if same(x, tail) { break s; } else {}
    let nx = x.next;
    if same(nx, some(x)) { break s; } else { take x as (k, a, b), g { free g; continue s, nx; } else { break s; } } } } }
  return s;
}''')
PAIRS = {
 'A2': ('out 1097; out ok; out 1010; continue s;', 'out 1097; out ok; out 1010; if ok == 0 { return s; } else { continue s; }'),
 'D2': (DEL, DEL.replace(' out 1100;', ' let (t, ok) = list_remove(t, head, tail, p); out 1100;')),
 'L2': (END, '  return s;\n'),
 'L3': (CLEAR, CLEAR.replace('continue t', 'break t')),
 'U1': (ALL, 'if ok == 1 { continue t, x.next, n + 1; }'),
 'U2': (CLEAR, CLEAR.replace('continue t;', 'let y = x.next; continue t;')),
 'U3': (DEL, DEL.replace('out 1;', 'out p.key;')),
 'G1': ('if p.key == key { break some(p); } else { continue p.next; }', 'if p.key < key { continue p.next; } else { break some(p); }'),
 'U4': U4,
}
OFF = {
 'A1': f(('return 1; } else { return 0; }\n}\nfn remove_node', 'return 1; } else { let e = init(g, D, key, none<Node>@D, none<Node>@D); return 0; }\n}\nfn remove_node')),
 'A2': f(PAIRS['A2']),
 'A3': f(('return 1; } else { return 0; }\n}\nfn remove_node', 'return 1; } else { p.next = none<Node>@D; return 0; }\n}\nfn remove_node')),
 'D1': f((TAKE, TAKE.replace('free g;', 'free g; free g;'))),
 'D2': f(PAIRS['D2']),
 'L1': f((TAKE + ' else { return S; }', 'return S;')),
 'L2': f(PAIRS['L2']),
 'L3': f(PAIRS['L3']),
 'S1': f(('  let n = x.next; let p = x.prev; x.next = none<Node>@S; x.prev = none<Node>@S;\n' + PREV + NEXT, '')),
 'S2': f((NEXT, MID)),
 'S3': f((PREV, FIRST)),
 'S4': f((NEXT, LAST)),
 'U1': f(PAIRS['U1']),
 'U2': f(PAIRS['U2']),
 'U3': f(PAIRS['U3']),
 'U4': f(U4),
 'W1': f((TAKE + ' else { return S; }', 'let o = match n { none { yield x; } some(q) { yield q; } }\n  ' + TAKE.replace('take x', 'take o') + ' else { return S; }')),
 'G1': f(PAIRS['G1']),
}
# 参考：公式の数に入れない
ALT = {
 'A2（最初の入れ方：何も返さずに戻る）': f(('out 1097; out ok; out 1010; continue s;', 'out 1097; out ok; out 1010; if ok == 0 { return ; } else { continue s; }')),
 'S3（番人の形でそのまま：前の next を直さない）': f((PREV, '')),
 'S4・S2（番人の形でそのまま：次の prev を直さない）': f((NEXT, '')),
 'C3 利用者がリンクを書く（by あり）': f(('    //OPS\n', '    head.next = none<Node>@S;\n    //OPS\n')),
}
