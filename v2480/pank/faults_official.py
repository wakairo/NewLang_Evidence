"""Vの公式な分類。Bの試作（NewLang_Evidence c89eee13 の b2480/）の言葉に、CONTRACT.md の誤りを入れる。
python3 -B faults_official.py B2480_DIR V2480_DIR OUT.tsv

入れ方の規則：C版への編集（tools/faults.py）に対応する行だけを変える。正しい版にある比較や、集合を閉じる行は、C版の編集が触れないので残す。
X2だけは例外。比較を残すと「削除したノードを覚えたまま」でなく「削除しない」誤りに変わり、しかも正しい版はその比較が無くても通るので、比較も外す。
別の読み方は「別の入れ方」として並べ、公式の数に入れない。"""
import pathlib, sys
B, V, OUT = sys.argv[1:]; sys.argv = ['v.py', V]; sys.path.insert(0, B)
import v, vlist as L
from mini import Checker, Reject, parse
from run import Run, Trap, Limit, UB
C, X = L.CORE, L.EXT
def f(src, *ps):
    for a, b in ps: assert src.count(a) == 1, (src.count(a), a); src = src.replace(a, b)
    return src
HEAD = ('if same(head, some(p)) { yield p.next; } else { yield head; }', 'if 0 == 0 { yield head; } else { yield head; }')
TAIL = ('if same(tail, some(p)) { yield p.prev; } else { yield tail; }', 'if 0 == 0 { yield tail; } else { yield tail; }')
PREV = ('  match p.prev { none {} some(a) { a.next = p.next; } }\n', ''); NEXT = ('  match p.next { none {} some(b) { b.prev = p.prev; } }\n', '')
TAKE = 'take p as (k, a, b), g { free g; return S, h, t, b, 1; } else { return S, head, tail, none<Node>@S, 0; }'
GH = '  if same(h, some(p)) { return S, head, tail, none<Node>@S, 0; } else {}\n'
GT = ('  if same(t, some(p)) { return S, head, tail, none<Node>@S, 0; } else {\n    ' + TAKE + ' }\n', '  ' + TAKE + '\n')
APP_A = 'out 1097; out ok; out 1010; continue s, h2, t2;'
OFF = {
 'A1': L.F['A1'], 'A2': f(C, (APP_A, 'out 1097; out ok; out 1010; if ok == 0 { return ; } else { continue s, h2, t2; }')), 'A3': L.F['A3'],
 'D1': L.F['D1'], 'D2': L.F['D2'], 'L1': L.F['L1'], 'L2': L.F['L2'], 'L3': L.F['L3'],
 'S1': f(C, HEAD, TAIL, PREV, NEXT), 'S2': L.F['S2'], 'S3': f(C, HEAD), 'S4': f(C, TAIL),
 'U1': L.F['U1'], 'U2': L.F['U2'], 'U3': L.F['U3'], 'U4': L.F['U4'],
 'W1': f(C, ('  let h = if same(head', '  let o = match p.next { none { yield some(p); } some(q) { yield some(q); } }\n  let h = if same(head'),
             (TAKE, 'match o { none { return S, head, tail, none<Node>@S, 0; } some(x) { ' + TAKE.replace('take p', 'take x') + ' } }')),
 'X1': L.F['X1'], 'X2': L.F['X2'],
 'X3': L.F['X3'], 'X4': L.F['X4'], 'X5': L.F['X5'], 'G1': L.F['G1']}
ALT = {
 'A2（閉じてから戻る）': L.F['A2'],
 'L2（閉じる行も忘れる）': f(C, ('  let (s2, h2, t2) = list_clear(s, h, t);\n  finalize s2;\n', '')),
 'S1（比較も無い）': f(C, HEAD, TAIL, PREV, NEXT, (GH, ''), GT), 'S3（比較も無い）': f(C, HEAD, (GH, '')), 'S4（比較も無い）': f(C, TAIL, GT),
 'X2（比較を残す）': f(X, ('  let k = if same(kept, some(p)) { yield none<Node>@D; } else { yield kept; }\n', '  let k = if 0 == 0 { yield kept; } else { yield kept; }\n')), '正しい版から比較だけを外す': f(C, (GH, ''), GT),
 '正しいX2の所から比較だけを外す': f(X, ('  if same(k, some(p)) { return none<Node>@D; } else { let ok = remove(D, l, p); return k; }', '  let ok = remove(D, l, p); return k;'))}
def one(name, src, ext):
    c = Checker(parse(src))
    try: c.check()
    except Reject as e: return ['静的', str(e), '', '', '']
    kind, sh = ('ext', 2) if ext else ('core', 0); cs = [x for x in v.CASES[kind] if x['name'] != 'many']
    n, first = v.runs(c, cs, v.SAN, sh); ref = 0
    for x in cs:
        q = Run(c.prog, v.enc(x), [z + sh for z in x['fail']], limit=20000)
        try: q.main()
        except (Trap, Limit): pass
        ref += q.stat['refused'] > 0          # UB はここで例外になり、測定全体が止まる
    assert 'SANITIZER' not in n, (name, n)
    return ['受理', str(ref), str(n.get('trap: nodes left', 0)), str(n.get('does not end', 0)), str(n.get('output differs', 0) + n.get('trace differs', 0))]
rows = ['\t'.join(['誤り', '検査', '拒否の理由／解放を断った例', '終わりの残り数で止まった例', '終わらない例', '出力か順だけが違う例'])]
for D, tag in ((OFF, ''), (ALT, '別: ')):
    for k, s in D.items(): rows.append('\t'.join([tag + k, *one(k, s, 'X' == k[0] or 'X2' in k)])); print(rows[-1], flush=True)
pathlib.Path(OUT).write_text('\n'.join(rows) + '\n')
