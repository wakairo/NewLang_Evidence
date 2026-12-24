"""#2491 問2：範囲の事実の規則の模型。python3 -I m2491_range_model.py [本数] [seed]
検査器が受理した乱数プログラムを、入力を変えて実行し、範囲外・桁あふれ・負の差が出ないかを見る。
事実は「評価済みの値」だけに付く。OFF に入れた規則を外すと、違反が出ることも確かめる。"""
import random, sys
import numpy as np
M = 8; INF = 99
class Rej(Exception): pass
class Bad(Exception): pass

class St:
    def __init__(s): s.D = np.zeros((1, 1), int); s.T = []; s.env = {}; s.sp = {}
    def cp(s):
        t = St(); t.D = s.D.copy(); t.T = list(s.T); t.env = dict(s.env); t.sp = dict(s.sp); return t
    def new(s):
        n = len(s.D); D = np.full((n+1, n+1), INF); D[:n, :n] = s.D; D[n, n] = 0
        D[n, 0] = M-1; D[0, n] = 0; s.D = D; return n
    def le(s, x, y, k):            # x - y <= k
        if k < s.D[x, y]: s.D[x, y] = k; s.close()
    def close(s):
        for _ in range(12):
            D = s.D; E = np.minimum(D, (D[:, :, None] + D[None, :, :]).min(1))
            for a, d, b in s.T:    # a + d = b
                for p, q in ((a, d), (d, a)):
                    E[b, p] = min(E[b, p], E[q, 0]); E[p, b] = min(E[p, b], E[0, q])
            for a, d, b in s.T:
                for a2, d2, b2 in s.T:
                    for p, q in ((a, d), (d, a)):
                        for p2, q2 in ((a2, d2), (d2, a2)):
                            if p == p2:            # 同じ数を足した2つは、差が等しい
                                E[b, b2] = min(E[b, b2], E[q, q2]); E[q, q2] = min(E[q, q2], E[b, b2])
            E = np.maximum(E, -INF)
            if (E == D).all(): break
            s.D = E
    def tri(s, a, d, b): s.T.append((a, d, b)); s.close()
    def fits(s, a, x, top):        # a + x <= top と言えるか
        if s.D[a, 0] + s.D[x, 0] <= -s.D[0, top]: return True
        for p, q, b in s.T:
            for u, w in ((p, q), (q, p)):
                for y, z in ((a, x), (x, a)):
                    if u == y and s.D[z, w] + s.D[b, top] <= (1 if 'offbyone' in OFF else 0): return True
        return False

def expr(s, e, n):
    k = e[0]
    if k == 'c': v = s.new(); s.le(v, 0, e[1]); s.le(0, v, -e[1]); return v
    if k == 'v': return s.env[e[1]]
    a, b = s.env[e[1]], s.env[e[2]]
    if k == '+':
        lim = s.new(); s.le(0, lim, -(M-1))
        if not s.fits(a, b, lim): raise Rej
        v = s.new(); s.tri(a, b, v); return v
    if k == '-':                   # a - b
        if s.D[b, a] > 0 and 'sub' not in OFF: raise Rej
        v = s.new(); s.tri(b, v, a); return v
def assume(s, c, t):
    op, a, b = c; a, b = s.env[a], s.env[b]
    if op == '<': s.le(a, b, -1) if t else s.le(b, a, 0)
    else: s.le(a, b, 0) if t else s.le(b, a, -1)
def writes(ss):
    w = set()
    for x in ss:
        if x[0] == 'set': w.add(x[1])
        if x[0] == 'if': w |= writes(x[2]) | writes(x[3])
        if x[0] == 'loop': w |= writes(x[4])
    return w

def join(base, A, B, pairs):
    """分かれる前 base の値だけを残し、pairs=(名前, Aの値, Bの値) を新しい値にする"""
    n = len(base.D); s = base.cp()
    def view(X, i):
        idx = list(range(n)) + [p[i] for p in pairs]; return X.D[np.ix_(idx, idx)]
    E = view(A, 1) if 'join' in OFF else np.maximum(view(A, 1), view(B, 2))
    for p in pairs: s.env[p[0]] = s.new()
    s.D = np.minimum(E, s.D) if len(pairs) == 0 else E.copy()
    np.fill_diagonal(s.D, 0); s.close(); return s

def run(s, ss):
    for x in ss: s = step(s, x)
    return s
def step(s, x):
    k = x[0]
    if k == 'let': v = expr(s, x[2], x[1]); s.env[x[1]] = v
    elif k == 'set':
        v = s.env[x[2]]
        if 'set' not in OFF: s.env[x[1]] = v
    elif k == 'elem':
        if s.D[s.env[x[2]], s.sp[x[1]]] > -1: raise Rej
    elif k == 'sub':
        st, c, L = s.env[x[3]], s.env[x[4]], s.sp[x[2]]
        if not s.fits(st, c, L): raise Rej
        s.sp[x[1]] = c             # 切り出した範囲の長さは count そのもの
    elif k == 'if':
        A = s.cp(); assume(A, x[1], True); A = run(A, x[2]); B = s.cp(); assume(B, x[1], False); B = run(B, x[3])
        r, a, b = x[4]
        pairs = [(m, A.env[m], B.env[m]) for m in s.env if A.env[m] != B.env[m]] + [(r, A.env[a], B.env[b])]
        s = join(s, A, B, pairs)
    elif k == 'loop':
        _, p, init, cond, body, nxt, r = x
        ch = [p] + ([] if 'loopset' in OFF else sorted(writes(body) & set(s.env)))
        e = s.cp(); e.env[p] = s.env[init]
        n = len(s.D); H = s.cp()
        for m in ch: H.env[m] = H.new()
        def view(X):
            idx = list(range(n)) + [X.env[m] for m in ch]; return X.D[np.ix_(idx, idx)]
        C = view(e)
        while True:
            H.D = C.copy(); np.fill_diagonal(H.D, 0); H.T = list(s.T); H.close()
            B = H.cp(); assume(B, cond, True); B = run(B, body); B.env[p] = B.env[nxt]
            V = view(B)
            if 'loop' in OFF: break
            keep = np.where(V <= C, C, INF); keep[0, :] = np.where(keep[0] == INF, 0, keep[0])
            keep[:, 0] = np.where(keep[:, 0] == INF, M-1, keep[:, 0]); keep[0, 0] = 0
            if (keep == C).all(): break
            C = keep
        out = H.cp(); assume(out, cond, False); out.env[r] = out.env[p]; del out.env[p]; s = out
    return s

def ex(env, sp, ss, fuel):
    for x in ss:
        fuel[0] -= 1
        if fuel[0] < 0: raise TimeoutError
        k = x[0]
        if k == 'let':
            e = x[2]
            v = e[1] if e[0] == 'c' else env[e[1]] if e[0] == 'v' else env[e[1]] + env[e[2]] if e[0] == '+' else env[e[1]] - env[e[2]]
            if not 0 <= v < M: raise Bad(x)
            env[x[1]] = v
        elif k == 'set': env[x[1]] = env[x[2]]
        elif k == 'elem':
            if env[x[2]] >= sp[x[1]]: raise Bad(x)
        elif k == 'sub':
            if env[x[3]] + env[x[4]] > sp[x[2]]: raise Bad(x)
            sp[x[1]] = env[x[4]]
        else:
            t = lambda c: env[c[1]] < env[c[2]] if c[0] == '<' else env[c[1]] <= env[c[2]]
            if k == 'if':
                q = t(x[1]); b = x[2] if q else x[3]; e2, s2 = dict(env), dict(sp); ex(e2, s2, b, fuel)
                for m in env: env[m] = e2[m]
                env[x[4][0]] = e2[x[4][1 if q else 2]]
            else:
                _, p, init, cond, body, nxt, r = x; cur = env[init]
                while True:
                    env[p] = cur
                    if not t(cond): break
                    e2, s2 = dict(env), dict(sp); ex(e2, s2, body, fuel)
                    for m in env: env[m] = e2[m]
                    cur = e2[nxt]; fuel[0] -= 1
                    if fuel[0] < 0: raise TimeoutError
                env[r] = cur; del env[p]

cnt = [0]; stats = dict(elem=0, sub=0, loop=0)
def nm(): cnt[0] += 1; return f"v{cnt[0]}"
def gen(R, s, depth, n):
    """1文ずつ作り、検査器が断った文は捨てる"""
    out = []
    for _ in range(n):
        vs = list(s.env); sp = list(s.sp); k = R.choice(['let']*4 + ['set'] + ['elem']*3 + ['sub']*2 + (['if']*3 + ['loop']*2 if depth else []))
        pick = lambda: R.choice(vs[-6:] + vs)
        try:
            if k == 'let': x = ('let', nm(), R.choice([('c', R.randrange(3)), ('+', pick(), pick()), ('-', pick(), pick()), ('-', pick(), pick())]))
            elif k == 'set': x = ('set', pick(), pick())
            elif k == 'elem': x = ('elem', R.choice(sp), pick())
            elif k == 'sub': x = ('sub', 's'+nm(), R.choice(sp), pick(), pick())
            elif k == 'if':
                c = (R.choice(['<', '<=']), pick(), pick()); A = s.cp(); assume(A, c, True); B = s.cp(); assume(B, c, False)
                a = gen(R, A, depth-1, R.randrange(1, 5)); b = gen(R, B, depth-1, R.randrange(0, 3))
                A2 = A.last; B2 = B.last
                x = ('if', c, a, b, (nm(), R.choice(list(A2.env)), R.choice(list(B2.env))))
            else:
                p = nm(); init = pick(); c = ('<', p, pick()); H = s.cp()
                H.env[p] = H.new(); assume(H, c, True)
                b = gen(R, H, depth-1, R.randrange(1, 5)); one = nm(); nx = nm()
                b += [('let', one, ('c', 1)), ('let', nx, ('+', p, one))]
                x = ('loop', p, init, c, b, R.choice([nx, nx, nx, R.choice(list(H.last.env))]), nm())
            s2 = step(s.cp(), x)
        except (Rej, KeyError): continue
        s = s2; out.append(x)
        if k in stats: stats[k] += 1
    # gen は状態を置き換えて進むので、最後の状態を呼び手へ返す
    gen_state[0] = s
    return out
gen_state = [None]
_g = gen
def gen(R, s, d, n):
    o = _g(R, s, d, n); s.last = gen_state[0]; return o

def trial(N, seed):
    R = random.Random(seed); bad = 0; slow = 0; first = None
    for _ in range(N):
        s = St(); 
        for v in ('a', 'b', 'n'): s.env[v] = s.new()
        L = s.new(); s.sp['s'] = L; s.env['len'] = L
        P = gen(R, s, 2, 9)
        for _ in range(60):
            i = [R.randrange(M) for _ in range(4)]
            try: ex(dict(a=i[0], b=i[1], n=i[2], len=i[3]), dict(s=i[3]), P, [400])
            except Bad as e: bad += 1; first = first or (P, i, e); break
            except TimeoutError: slow += 1
    return bad, slow, first
if __name__ == '__main__':
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 2000; seed = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    only = sys.argv[3:] or ['', 'join', 'loop', 'set', 'loopset', 'sub', 'offbyone']
    for o in only:
        OFF = {o} - {'', '-'}
        for k in stats: stats[k] = 0
        b, sl, f = trial(N, seed); print(f"外した規則={o or 'なし'}\t違反={b}/{N}\t打切り={sl}\t{stats}", flush=True)
        if o in ('', '-') and f: print(f)
