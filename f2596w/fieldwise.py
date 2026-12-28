"""全部の欄を別々に書く関数の要約は「丸ごと」と言わず、欄の名前を並べる（PR 2623 の effect_told が同じとみなす）。
呼ぶ側が丸ごとの値として覚えた事を、欄ごとの効果が全部消すか。python3 fieldwise.py newlangc…　悪は全部断る、良は同じ形で書かない物"""
import sys,subprocess,tempfile,itertools
WID='fn next(n: usize, from: usize) -> usize { loop (i = from) { if (i < n && i % usize(3) != usize(0)) { continue(i + usize(1)); } else { break i; } } }\n'
PIE='let pieces = loop (at = usize(0), k = usize(0)) { let t = next(n, at); if (t < n) { continue(t + usize(1), k + usize(1)); } else { break k; } }; '
B='usize(18446744073709551615)'
T='struct P { i: usize, j: usize }\nstruct N { p: P, k: usize }\nstruct A3 { p: P, q: P }\nsum S { X(P), Y, }\nstruct E { }\n'.replace('struct E { }\n','')
P1='P { i: usize(1), j: usize(1) }'
ty={'P':(P1,['@i','@j'],P1.replace('usize(1)',B)),'N':(f'N {{ p: {P1}, k: usize(1) }}',['@p@i','@p@j','@k'],None),'A3':(f'A3 {{ p: {P1}, q: {P1} }}',['@p@i','@p@j','@q@i','@q@j'],None)}
def store(pl,v):   # @の連鎖は1つずつ取り出す
    x=pl.strip('@').split('@'); return f'store(a@{x[0]}, {v}); ' if len(x)==1 else f'{{ let g = a@{x[0]}; store(g@{x[1]}, {v}); }}; '
def val(v,pl):
    x=pl.strip('@').split('@'); return (f'{v}@{x[0]}','') if len(x)==1 else ('w1@'+x[1],f'let w1 = {v}@{x[0]}; ')
R={}
for t,(init,fs,_) in ty.items():
    for wide,how in itertools.product((0,1),('じか','1つずつの関数','2段')):
        for bad in (0,1):
            v=B if bad else 'usize(1)'
            put=f'fn put(r: ref<write,usize>, v: usize) -> unit {{ store(r, v); }}\n'
            def w(pl):
                if how=='じか': return store(pl,v)
                return store(pl,v).replace('store(','put(')
            body=''.join(w(f) for f in fs)
            h=WID+put+f'fn h0(a: ref<write,{t}>, n: usize) -> usize {{ {PIE if wide else "let pieces = n; "}{body}pieces }}\n'
            h+=f'fn h(a: ref<write,{t}>, n: usize) -> usize {{ {"h0(a, n)" if how=="2段" else body+"n"} }}\n' if how!='1つずつの関数' else f'fn h(a: ref<write,{t}>, n: usize) -> usize {{ h0(a, n) }}\n'
            for f in fs:
                e,pre=val('v',f); e0,pre0=val('v0',f); pre0=pre0.replace('w1','w0'); e0=e0.replace('w1','w0')
                users={'丸ごと置いて丸ごと読む':f'store(a, {init}); let z = h(a, n); let v = read(a); {pre}{e} + usize(1)',
                'assertの後':f'let v0 = read(a); {pre0}if ({e0} == usize(1)) {{ let z = h(a, n); let v = read(a); {pre}{e} + usize(1) }} else {{ usize(0) }}',
                '2回':f'store(a, {init}); let z = h(a, n); let z2 = h(a, n); let v = read(a); {pre}{e} + usize(1)',
                '引く':f'store(a, {init}); let v0 = read(a); let z = h(a, n); let v = read(a); {pre0}{pre}{e0} - {e}',
                'replace':f'store(a, {init}); let z = h(a, n); let v = replace(a, {init}); {pre}{e} + usize(1)'}
                for u,x in users.items(): R[('悪' if bad else '良')+f' {t}{f} 広い{wide} {how} {u}']=T+h+f'fn f(a: ref<write,{t}>, n: usize) -> usize {{ {x} }}\nfn main() -> i32 {{ i32(0) }}\n'
def ck(k,t,o='--check'):
    with tempfile.NamedTemporaryFile('w',suffix='.nl') as h: h.write(t); h.flush(); q=subprocess.run([k,o,h.name],capture_output=True,text=True); return q.returncode,q.stderr,q.stdout
for k in sys.argv[1:]:
    c={}; shown=set()
    for n,t in R.items():
        rc,e,_=ck(k,t); y=n[0]+('受理' if rc==0 else '断る' if rc==3 else str(rc)); c[y]=c.get(y,0)+1
        if n[0]=='悪' and rc!=3: print('!!! 誤受理',n)
        if n[0]=='良' and rc:
            m=e.split('error')[-1][:110]
            if m not in shown: shown.add(m); print(n,m.strip())
    print(k,len(R),c)
