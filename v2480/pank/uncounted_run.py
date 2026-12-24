"""数えない版を走らせる。python3 -B uncounted_run.py B2480_DIR V2480_DIR good | faults OUT.tsv [join]
Release：数を何も持たない（C裁定 8023719033 で、集合の残り数も言語に入れないと決まった）。
Debug：数え、残り数も終わりに報告し、`unchecked` の前提が破れた解放の直前で止まる（終了コード4）。"""
import os, pathlib, sys
from concurrent.futures import ThreadPoolExecutor
sys.argv0 = list(sys.argv); B, V, WHAT = sys.argv[1:4]; OUT = sys.argv[4] if len(sys.argv) > 4 else None; sys.argv = ['v.py', V]; sys.path[:0] = [B, os.path.dirname(os.path.abspath(__file__))]
import v, uncounted_src, join_src
from mini import Checker, Reject, parse
from run import Gen, Limit, Run, Trap, UB
JOIN = 'join' in sys.argv0; U = join_src if JOIN else uncounted_src
def sub(t, a, b): assert t.count(a) == 1, (t.count(a), a); return t.replace(a, b)
class Mode(Gen):
    debug = False
    def program(s):
        t = super().program()
        if s.debug: return sub(t, '#define BUSY(T,p) (((struct T *)(p))->refs != 0)', '#define BUSY(T,p) (((struct T *)(p))->refs != 0 && (fputs("unchecked\\n", stderr), fflush(stdout), _Exit(4), 1))')
        t = sub(t, '#define REFS size_t refs;', '#define REFS'); t = sub(t, "do { if (p) ((struct T *)(p))->refs += (size_t)(by); } while (0)", '((void)0)')
        t = sub(t, '(((struct NLdom *)(d))->live += (size_t)(by))', '((void)0)'); t = sub(t, '(((struct NLdom *)(d))->live == 0)', '1')
        return sub(t, '#define BUSY(T,p) (((struct T *)(p))->refs != 0)', '#define BUSY(T,p) 0')
def use(debug): v.Gen = type('G', (Mode,), {'debug': debug})
def checked(src):
    c = Checker(parse(src)); st = c.check(); bad = uncounted_src.by_ok(c.prog, U.BY)
    if bad: raise Reject('BY link written outside the list: ' + ', '.join(bad))
    return c, st
if __name__ == '__main__' and WHAT == 'good':
    for n, s in (('core', U.CORE), *U.CH.items()):
        c, st = checked(s)
        for dbg in (False, True):
            use(dbg)
            for fl in (('-O2',), v.SAN): print(n, st, 'Debug' if dbg else 'Release', fl[-1], len(v.CASES[n]), v.runs(c, v.CASES[n], fl, 2)[0], flush=True)

if __name__ == '__main__' and WHAT == 'faults':
    if JOIN: import join_faults as F
    else: import uncounted_faults as F
    cs = [x for x in v.CASES['core'] if x['name'] != 'many']
    class Q(Run):                        # 独立の実行器。try_remove が断った回数も数える
        no = 0
        def call(s, f, args):
            r = super().call(f, args); s.no += f == 'try_remove' and r[-1] == 0; return r
    def broken(c):                       # 解放の時に前提が破れた例と、解放が断られた例
        n = m = 0
        for x in cs:
            q = Q(c.prog, v.enc(x), [z + 2 for z in x['fail']], unchecked=True, limit=20000)
            try: q.main()
            except Limit: pass
            except UB as e:
                if str(e) not in ('leak', 'backing leaked', 'closure: link to ended node'): raise
                n += str(e)[0] == 'c'
            m += q.no > 0
        return f'{n}\t{m}'
    rows = ['\t'.join(['誤り', '検査', '拒否の理由／前提が破れた例', '解放が断られた例', 'Release: ASanの報告', 'Release: 終わらない', 'Release: 出力が違う', 'Release: 出力は同じで解放の順か漏れが違う', 'Release: 正しい版と同じ', 'Debug: 解放の直前で止まる', 'Debug: 残り数で止まる', 'Debug: その他'])]
    for D, tag in ((F.OFF, ''), (F.ALT, '別: ')):
        for k, s in D.items():
            try: c, _ = checked(s)
            except Reject as e: rows.append('\t'.join([tag + k, '静的', str(e)] + [''] * 9)); print(rows[-1], flush=True); continue
            use(False); r = v.runs(c, cs, v.SAN, 2)[0]; use(True); d = v.runs(c, cs, v.SAN, 2)[0]
            g = lambda n, *ks: str(sum(n.pop(z, 0) for z in ks))
            row = [tag + k, '受理', broken(c), g(r, 'SANITIZER'), g(r, 'does not end'), g(r, 'output differs'), g(r, 'trace differs'), g(r, 'same'), g(d, 'exit 4'), g(d, 'trap: nodes left'), str({a: b for a, b in d.items() if a != 'same'} or 0)]
            assert not r, (k, r); rows.append('\t'.join(row)); print(rows[-1], flush=True)
    pathlib.Path(OUT).write_text('\n'.join(rows) + '\n')
