"""段3（#2596）で新しく要約を使う、byte を貸す関数（export(c) も）の乱数。ref・span・固定配列・Option・struct の欄の byte を読み書きし、呼んだ前と後の値を添字に使う。
重なる貸出し、部分の貸出し、読んだ後に残した ref を混ぜる。usage: bytes35.py 基準 候補 種 本数 | show 種"""
import random,sys
T='struct P { a: byte, b: byte, n: u8 }\n'
V=lambda x:f'byte(u8({x}))'
F={ # 仮引数、本体。呼ぶ側は型に合う物を貸す
 'put':('w','store(w, byte(u8(9))); u8(0)'),'get':('r','let v = read(r); u8(v)'),'cpy':('w r','let v = read(r); store(w, v); u8(1)'),
 'swp':('w v','let x = read(w); let y = read(v); store(w, y); store(v, x); u8(1)'),
 'pa':('A i','if (i < usize(4)) { store(element(array_span(A), i), byte(u8(9))); u8(0) } else { u8(1) }'),
 'p2':('A','store(element(array_span(A), usize(2)), byte(u8(9))); u8(0)'),'ga':('R i','if (i < usize(4)) { let v = read(element(array_span(R), i)); u8(v) } else { u8(1) }'),
 'ps':('S i','if (i < len(S)) { store(element(S, i), byte(u8(9))); u8(0) } else { u8(1) }'),'gs':('Q i','if (i < len(Q)) { let v = read(element(Q, i)); u8(v) } else { u8(1) }'),
 'cs':('S Q','if (usize(1) < len(S)) { if (usize(0) < len(Q)) { let v = read(element(Q, usize(0))); store(element(S, usize(1)), v); u8(0) } else { u8(1) } } else { u8(2) }'),
 'pp':('p','store(p@b, byte(u8(9))); u8(0)'),'gp':('o','let v = read(o@a); u8(v)'),'op':('m','match m { None => { u8(0) }, Some(v) => { u8(v) }, }'),
 'lp':('S','let z = loop (i = usize(0)) { if (i < len(S)) { store(element(S, i), byte(u8(3))); continue(i + usize(1)); } else { break i; } }; u8(0)'),
}
TY={'w':'ref<write,byte>','v':'ref<write,byte>','r':'ref<read,byte>','A':'ref<write,Array<byte,4>>','R':'ref<read,Array<byte,4>>','S':'span<write,byte>','Q':'span<read,byte>','p':'ref<write,P>','o':'ref<read,P>','m':'Option<byte>','i':'usize'}
def prog(seed):
    r=random.Random(seed); N=r.sample(list(F),r.randint(2,5)); t=T; G={}
    for f in N:
        ps=F[f][0].split(); ex=all(p not in('p','o') for p in ps) and r.random()<.4; G[f]=ps
        t+=('export(c) ' if ex else '')+f'fn {f}({", ".join(("nonnull " if ex and p not in "im" else "")+p+": "+TY[p] for p in ps)}) -> u8 {{ {F[f][1]} }}\n'
    for i in range(r.choice((0,1,2))):   # 受け取った物をもう1段渡す
        f=r.choice(list(G)); ps=G[f]; g=r.choice([x for x in G if set(G[x])<=set(ps)] or [f])
        pre='let v0 = read(element(array_span(R), usize(1))); ' if 'R' in ps else 'let v0 = read(w); ' if 'w' in ps else ''
        t+=f'fn h{i}({", ".join(p+": "+TY[p] for p in ps)}) -> u8 {{ {pre}let x = {f}({", ".join(ps)}); let y = {g}({", ".join(G[g])}); '+('let u = u8(v0); if (x < u) { u } else { y }' if pre else 'if (x < y) { x } else { y }')+' }\n'; G[f'h{i}']=ps
    n=0; b=''; O=[]; mix=r.choice((0,.1,.6))
    names={'x':'byte','y':'byte','a':'Array<byte,4>','c':'Array<byte,4>','q':'P'}
    b+=f'let x = {V(1)}; let y = {V(2)}; let a = Array<byte,4> {{ {V(1)}, {V(2)}, {V(3)}, {V(0)} }}; let c = Array<byte,4> {{ {V(3)}, {V(1)}, {V(0)}, {V(2)} }}; let q = P {{ a: {V(1)}, b: {V(2)}, n: u8(3) }}; '
    for _ in range(r.randint(2,7)):
        n+=1; k=r.random()
        if k<.55:
            f=r.choice(list(G)); L=[]; A=[]; used={}
            for j,p in enumerate(G[f]):
                if p=='i': A.append(f'usize({r.choice((0,1,2,3,4))})'); continue
                if p=='m': A.append(r.choice((f'Option<byte>::Some({r.choice("xy")})','Option<byte>::None'))); continue
                wr=p in 'wvASp'; cls='byte' if p in 'wvr' else 'P' if p in 'po' else 'arr'
                free=lambda o: r.random()<mix or o not in used or (not wr and not used[o])
                if cls=='byte': C=['x','y','q@a','q@b','a#','c#']
                elif cls=='P': C=['q']
                else: C=['a','c']
                C=[o for o in C if free(o.split('@')[0].strip('#'))] or C; o=r.choice(C); base=o.split('@')[0].strip('#'); used[base]=used.get(base,False) or wr
                l=f'l{n}_{j}'; wsp=wr or used[base]
                L.append((base,l,'write' if wr else 'read'))
                if o.endswith('#'): A.append(f'element(array_span({l}), usize({r.randrange(4)}))')
                elif '@' in o: A.append(f'{l}@{o[2:]}')
                elif p in 'SQ': A.append(f'array_span({l})')
                else: A.append(l)
            e=f'{f}({", ".join(A)})'
            for o,l,w in reversed(L): e=f'loan_{w}({o}) {{ |{l}| {e} }}'
            b+=f'let o{n} = {e}; '; O.append(f'o{n}')
        elif k<.8:
            o=r.choice('xyacq'); e={'x':'read(l)','y':'read(l)','q':f'read(l@{r.choice("ab")})'}.get(o,f'read(element(array_span(l), usize({r.randrange(4)})))'); b+=f'let b{n} = loan_read({o}) {{ |l| {e} }}; let o{n} = u8(b{n}); '; O.append(f'o{n}')
        elif O: b+=f'let t{n} = Array<u8,4> {{ u8(1), u8(2), u8(3), u8(4) }}; let j{n} = loan_read(t{n}) {{ |zz| read(element(array_span(zz), usize({r.choice(O)}))) }}; '
    return t+f'export(c) fn go(c0: bool) -> u8 {{ {b}{O[-1] if O else "u8(0)"} }}\nfn main() -> unit {{ unit }}\n'
if __name__=='__main__':
    import subprocess,collections,re
    from concurrent.futures import ThreadPoolExecutor
    if sys.argv[1]=='show': print(prog(int(sys.argv[2]))); sys.exit()
    A,B=sys.argv[1:3]; S,N=int(sys.argv[3]),int(sys.argv[4])
    def ck(k,p): q=subprocess.run([k,'/dev/stdin'],input=p,capture_output=True,text=True); m=re.search(r'\[([A-Z0-9-]+)\]',q.stderr); return q.returncode,m and m[1],re.sub(r'sources sha256:\S*|compiler[^\n]*','',q.stdout)
    def one(i): p=prog(S+i); return S+i,ck(A,p),ck(B,p)
    c=collections.Counter(); w=collections.Counter(); D2=[]
    with ThreadPoolExecutor(4) as ex:
        for i,a,b in ex.map(one,range(N)):
            k='同じ' if a==b else 'Cの文字が違う' if a[:2]==b[:2] else '新しく受理' if b[0]==0 else '失う' if a[0]==0 else '理由が違う'; c[k,'受理' if b[0]==0 else '断る']+=1; w[a[1]]+=1
            if k!='同じ': D2.append((k,i,a[1],b[1]))
    print(dict(c)); print(w.most_common(14)); print(collections.Counter((d[0],d[2],d[3]) for d in D2).most_common(10)); print(D2[:12])
