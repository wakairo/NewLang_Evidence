"""`join` の形へ入れる誤り。結果を見る前にcommitした。規則は UNCOUNTED.md の2節と5節。"""
from join_src import CORE
import uncounted_faults as D
def f(*ps, src=CORE):
    for a, b in ps: assert src.count(a) == 1, (src.count(a), a); src = src.replace(a, b)
    return src
REM = 'unlink(S, x); let (s, ok) = try_remove(S, x); return s, ok;'
PN, QP = ' p.next = b; }', ' q.prev = a; }'
KEEP = ' match n { none { let (s, ok) = try_remove(S, x); return s, ok; } some(o) { let (s, ok) = try_remove(S, o); return s, ok; } }'
CHK = '  match x.next { none {} some(n) { return S, 0; } }\n  match x.prev { none {} some(p) { return S, 0; } }\n'
INS = 'let n = p.next; join2(D, some(e), n); join2(D, some(p), some(e)); return 1; } else { return 0; }'
FREE = 'take x as (k, a, b), g { free g; return S, 1; }'
def same(k): # 直接書く形と同じ文を変えるもの
    a, b = D.PAIRS[k]; return f((a, b))
OFF = {
 'A1': f((INS, INS.replace('else { return 0; }', 'else { let e = init(g, D, key, none<Node>@D, none<Node>@D); return 0; }'))),
 'A2': same('A2'), 'A3': f((INS, INS.replace('else { return 0; }', 'else { join2(D, some(p), none<Node>@D); return 0; }'))),
 'D1': f((FREE, FREE.replace('free g;', 'free g; free g;'))), 'D2': same('D2'),
 'L1': f((REM, 'unlink(S, x); return S, 1;')), 'L2': same('L2'), 'L3': same('L3'),
 'S1': f((REM, REM.replace('unlink(S, x); ', ''))),
 'S2': f((QP, ' match q.next { none { q.prev = a; } some(z) {} } }')),
 'S3': f((PN, ' match p.prev { none {} some(z) { p.next = b; } } }')),
 'S4': f((QP, ' match q.next { none {} some(z) { q.prev = a; } } }')),
 'U1': same('U1'), 'U2': same('U2'), 'U3': same('U3'), 'U4': same('U4'),
 'W1': f((REM, 'let n = x.next; unlink(S, x);' + KEEP)), 'G1': same('G1'),
}
ALT = {
 'S1（解放前の確認も書かない）': f((REM, REM.replace('unlink(S, x); ', '')), (CHK, '')),
 '確認だけ書かない（切離しは正しい）': f((CHK, '')),
 '確認が片側だけ＋切り離さない': f((REM, REM.replace('unlink(S, x); ', '')), ('  match x.next { none {} some(n) { return S, 0; } }\n', '')),
 'unlink が前だけ外す': f(('join2(D, x.prev, x.next); return ;', 'join2(D, x.prev, none<Node>@D); return ;')),
 'unlink が次だけ外す': f(('join2(D, x.prev, x.next); return ;', 'join2(D, none<Node>@D, x.next); return ;')),
 'join が p.next を書かない（いつも）': f((PN, ' }')),
 'join が q.prev を書かない（いつも）': f((QP, ' }')),
 'join が a の古い相手を外さない': f(('match p.next { none {} some(old) { old.prev = none<Node>@D; } }', '')),
 'join が b の古い相手を外さない': f(('match q.prev { none {} some(old) { old.next = none<Node>@D; } }', '')),
 'U4（全解放が try_remove を使う）': f((D.U4[0], D.U4[1].replace('take x as (k, a, b), g { free g; continue s, nx; } else { break s; }', 'let (t, ok) = try_remove(s, x); if ok == 1 { continue t, nx; } else { break t; }'))),
 'C3 利用者がリンクを書く（by あり）': f(('    //OPS\n', '    head.next = none<Node>@S;\n    //OPS\n')),
 '利用者が join を勝手に呼ぶ（head と空）': f(('    //OPS\n', '    join2(s, some(head), none<Node>@S);\n    //OPS\n')),
}
