"""#2693（carry35.py）と #2697（chasetab36.py）の例を、「引数で受け取る」「その場で組む」から「関数が返した物をその場で使う」へ替えて流す。答え（良・悪）は替えても同じ。
形  carry： mk＝持ち主の積を全部、関数 mk で組む / id＝渡す所（くり返しの初め、continue、break、腕の値）を id(…) に通す / mkid＝両方 / made＝確保から組むまでを1つの関数が返す / num＝隣の数を関数の結果に / two＝中で確保し直さず、mk を2段の関数で
    chase： id＝使う ptr を全部 idp(x) に / nx＝先をたどる所を関数 nx の結果に / both＝両方 / pack＝3本を積で返す関数から受け取る（言語が積を断る） / opt＝Option で返す関数の match から / call＝呼ぶ側が関数の返した ptr を渡す / all＝全部
usage: given36.py carry|chase 形 間隔 コンパイラ…    given36.py show carry|chase 形 番号"""
import sys,re,subprocess,collections,os
from concurrent.futures import ThreadPoolExecutor
def inner(t,i):   # t[i]=='{' の対応する '}' の次
    d=0
    while True:
        d+=(t[i]=='{')-(t[i]=='}'); i+=1
        if not d: return i
def split(s):
    o=[]; d=0; c=''
    for ch in s:
        d+=(ch in '{(<')-(ch in '})>')
        if ch==',' and d==0: o.append(c); c=''
        else: c+=ch
    return o+[c]
def mkall(t,call):   # 式の T { … } を call(値…) に
    i=0
    while True:
        m=re.compile(r'(?<!let )(?<!struct )(?<!-> )\bT \{').search(t,i)
        if not m: return t
        j=inner(t,m.end()-1); v=[x.split(':',1)[1].strip() for x in split(t[m.end():j-1])]; n=call(v); t=t[:m.start()]+n+t[j:]; i=m.start()+len(call([])) if 0 else m.start()+2
def carry(t,mode):
    a=t.index('struct T {'); b=inner(t,a+9); flds=[x.split(':',1) for x in split(t[a+10:b-1])]; dec=', '.join(f'{x.strip()}: {y.strip()}' for x,y in flds); cons='T { '+', '.join(f'{x.strip()}: {x.strip()}' for x,_ in flds)+' }'
    F=f'fn mk({dec}) -> T {{ {cons} }}\n'; I='fn id(o: T) -> T { o }\n'; rest=t[b+1:]
    if mode in('mk','mkid','two'): rest=mkall(rest,lambda v:f'mk({", ".join(v)})')
    if mode=='two': F=F.replace('fn mk','fn mk0')+f'fn mk({dec}) -> T {{ mk0({", ".join(x.strip() for x,_ in flds)}) }}\n'
    if mode in('id','mkid'):
        rest=re.sub(r'(loop \((?:i = u8\(0\), |l = u8\(0\), )?)([tu]) = (\w+)',r'\1\2 = id(\3)',rest)
        rest=re.sub(r'break ([tpu]|p0);',r'break id(\1);',rest); rest=re.sub(r'continue\((t|p|u|p0|p5),',r'continue(id(\1),',rest); rest=re.sub(r'continue\((l \+ u8\(1\)), (\w)\)',r'continue(\1, id(\2))',rest)
        rest=re.sub(r'let T \{([^}]*)\} = (\w+);',r'let T {\1} = id(\2);',rest); rest=re.sub(r'\}? else \{ (t|o|u) \}',lambda m:m[0].replace('{ '+m[1],f'{{ id({m[1]})'),rest)
    if mode=='made':
        m=re.search(r'let OneBacking \{ allocation: a0.*?let y0 = .*?\}, q\) \}; ',rest); k=re.search(r'let o = (T \{)',rest)
        if not m: return None
        body=m[0]; out='x' in body and 'let x = ' in body; j=inner(rest,k.end()-1); v=rest[k.end():j-1]; j0='j0' in v
        if 'a: a0, k:' in v and 'd: d0' not in v:   # Domain は外で作って渡す
            body=body.replace('let x = lifetime_domain(); ',''); fn=f'fn made(g: OneBacking, x: ref<read,LifetimeDomain>, j0: usize) -> T {{ {body.replace("loan_read(x) { |q| initialize(s0,","{ initialize(s0,").replace("}, q) };","}, x) };")}T {{{v}}} }}\n'; use='let x = lifetime_domain(); '; c='loan_read(x) { |q| made(g, q, j0) }'
        else: fn=f'fn made(g: OneBacking, j0: usize) -> T {{ {body.replace("let x = lifetime_domain(); ","")}T {{{v}}} }}\n'; use='let x = lifetime_domain(); '; c='made(g, j0)'
        rest=rest[:k.start()]+f'let o = {c};'+rest[j+1:]; rest=rest.replace(m[0],use); F=fn
    if mode=='num': F='fn nine() -> usize { usize(9) }\nfn one() -> usize { usize(1) }\nfn no() -> bool { false }\nfn yes() -> bool { true }\n'; rest=re.sub(r'k: (usize\(9\)|usize\(1\)|false|true)|(w@k, )(usize\(9\)|usize\(1\)|false|true)',lambda m:('k: ' if m[1] else m[2])+{'usize(9)':'nine()','usize(1)':'one()','false':'no()','true':'yes()'}[m[1] or m[3]],rest)
    return t[:b+1]+(F+I)+rest
ST=', s: ref<read,LifetimeDomain>'
def chase(t,mode):
    a=t.index('fn f(p'); b=t.index('export(c)'); f=t[a:b]; c=t[b:]
    H='fn idp(x: ptr<N>) -> ptr<N> { x }\nfn nx(x: ptr<N>'+ST+') -> Option<ptr<N>> { let r = ref_from_ptr(read, x, s); read(r@next) }\n'+('struct W { a: ptr<N>, b: ptr<N>, c: ptr<N> }\nfn pack(p: ptr<N>, q: ptr<N>, o: ptr<N>) -> W { W { a: p, b: q, c: o } }\n' if mode=='pack' else '')
    if mode in('nx','both','all'): f=re.sub(r'\{ let r = ref_from_ptr\(read, (\w+), s\); read\(r@next\) \}',r'nx(\1, s)',f); f=re.sub(r'let (m\w*) = (nx\(\w+, s\)); match \1 ',r'match \2 ',f)
    if mode in('id','both','all'):   # ref_from_ptr は名前しか受けないので、関数の結果を直前で束ねる。呼出しと Some の中はその場で
        f=re.sub(r'let (\w+) = ref_from_ptr\((read|write), (\w+), s\)',r'let z\1 = idp(\3); let \1 = ref_from_ptr(\2, z\1, s)',f)
        f=re.sub(r'(?<!fn )\b(nx|h[lk]|rk)\((\w+)',r'\1(idp(\2)',f); f=re.sub(r'(hl\(idp\(\w+\), )([pqo]),',r'\1idp(\2),',f); f=re.sub(r'::Some\(([pqo])\)(?! =>)',r'::Some(idp(\1))',f)
    if mode=='pack': i=f.index('{ ')+2; f=f[:i].replace('f(p:','f(p_:').replace(' q:',' q_:').replace(' o:',' o_:')+'let W { a: p, b: q, c: o } = pack(p_, q_, o_); '+f[i:]
    if mode=='opt': i=f.index('{ ')+2; f=f[:i].replace('f(p:','f(p_:').replace(' q:',' q_:')+'match opt(q_) { None => { u8(1) }, Some(q) => { let p = idp(p_); '+f[i:].rstrip()[:-1]+' }, } }\n'; H+='fn opt(x: ptr<N>) -> Option<ptr<N>> { '+'Option<ptr<N>>::Some(x) }\n'
    if mode in('call','all'): c=re.sub(r'f\((\w+), (\w+), (\w+), c, e, s\)',r'f(idp(\1), idp(\2), idp(\3), c, e, s)',c); c=re.sub(r'::Some\((\w)\)',r'::Some(idp(\1))',c)
    if mode=='num': H+='fn five() -> u8 { u8(5) }\n'; f=f.replace('u8(5)','five()')
    return t[:a]+H+f+c
def load(w):
    if w=='carry':
        import carry35; return [(n,ok,t) for n,ok,t in carry35.cases() if n[1] in('数','bool','積','同じ数')]
    import chasetab36; return [(x[:4],not x[4],x[5]) for x in chasetab36.L]
if __name__=='__main__':
    A=sys.argv[1:]; sh=A[0]=='show'; A=A[sh:]; w,mode=A[:2]; L=load(w); T=carry if w=='carry' else chase; g=lambda x:x[2] if mode=='元' else T(x[2],mode)
    if sh: x=L[int(A[2])]; print('#',x[:2],file=sys.stderr); print(g(x)); sys.exit()
    X=[(i,x[0],x[1],u) for i,x in enumerate(L) if i%int(A[2])==0 and (u:=g(x))]
    print(w,mode,len(X),'本、悪',sum(not x[2] for x in X),'替わった',sum(x[3]!=L[x[0]][2] for x in X))
    def one(K,x): q=subprocess.run([K,'--check','/dev/stdin'],input=x[3],capture_output=True,text=True); m=re.search(r'\[([A-Z0-9-]+)\]',q.stderr); return q.returncode,m and m[1]
    for K in A[3:]:
        with ThreadPoolExecutor(4) as e: R=list(e.map(lambda x:one(K,x),X))
        h=[x for x,r in zip(X,R) if r[0]==0 and not x[2]]; gd=collections.Counter(r[1] or '受理' for x,r in zip(X,R) if x[2])
        print(' ',K[-24:],'!!! 誤受理' if h else '誤受理',len(h),[x[0] for x in h[:6]],'良',dict(gd.most_common(5)),'悪',dict(collections.Counter(r[1] or '受理' for x,r in zip(X,R) if not x[2]).most_common(4)),flush=True)
