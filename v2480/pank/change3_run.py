"""変更3を「新しい挿入の関数を1つ足す」形で実際に行い、足した関数を誤ったときに `unchecked` の前提が破れるかを見る。
python3 -B change3_run.py B2480_DIR V2480_DIR OUT.tsv"""
import pathlib, sys
OUT = sys.argv[3]; sys.argv[3] = 'none'
import uncounted_run as R, uncounted_src as U, join_src as J
from mini import Reject
CALL = ('let ok = insert_after(s, p, j);', 'let ok = list_insert_after(s, p, j);')
HEAD = 'fn list_insert_after(D: domain, p: ptr<Node>@D, key: u32) -> (u32) {\n  alloc Node as g { let e = init(g, D, key, none<Node>@D, none<Node>@D); let n = p.next; '
TAIL = ' return 1; } else { return 0; }\n}\nfn list_append'
def add(src, body):
    for a, b in (CALL, ('fn list_append', HEAD + body + TAIL)): assert src.count(a) == 1, a; src = src.replace(a, b)
    return src
D1, D2, D3, D4 = 'e.prev = some(p); ', 'e.next = n; ', 'p.next = some(e); ', 'match n { none {} some(q) { q.prev = some(e); } }'
J1, J2 = 'join2(D, some(e), n); ', 'join2(D, some(p), some(e));'
T = [('直接書く形', U, D1 + D2 + D3 + D4, [('e.prev を忘れる', D2 + D3 + D4), ('e.next を忘れる', D1 + D3 + D4), ('p.next を忘れる', D1 + D2 + D4), ('次の prev を忘れる', D1 + D2 + D3)]),
     ('join の形', J, J1 + J2, [('1本目の join を忘れる', J2), ('2本目の join を忘れる', J1), ('引数を逆にする', 'join2(D, n, some(e)); join2(D, some(e), some(p));'), ('順を逆にする', J2 + ' ' + J1)])]
rows = ['形\t足した関数\t`by` に足さずに受理されるか\t検査\t前提が破れた例\tASanの報告\t正しい版と同じ']
cs = R.v.CASES['change3']
for name, M, good, bad in T:
    for k, body in [('正しい', good)] + bad:
        c = R.Checker(R.parse(add(M.CH['change3'], body))); c.check(); need = U.by_ok(c.prog, M.BY); n = 0
        for x in cs:
            q = R.Run(c.prog, R.v.enc(x), [z + 2 for z in x['fail']], unchecked=True, limit=20000)
            try: q.main()
            except R.Limit: pass
            except R.UB as e: n += str(e) == 'closure: link to ended node'
        R.use(False); r = R.v.runs(c, cs, R.v.SAN, 2)[0]
        rows.append('\t'.join([name, k, 'いいえ' if need else 'はい', '受理', str(n), str(r.get('SANITIZER', 0)), str(r.get('same', 0))])); print(rows[-1], flush=True)
pathlib.Path(OUT).write_text('\n'.join(rows) + '\n')
