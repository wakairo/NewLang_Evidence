"""chase36.py の形を、軸で全部ならべる（#2697）。1つの関数の中で、何かを替えた後に、もう一度 ptr をたどる。
替える所 × 替える物 × 1度目の道 × 2度目の道 × 後でする事 × p の先の状態（ふつう、読むだけ、終わっている、別の Domain） × 呼び方。
正解は2つの条件の4通りをまねて動かして付ける。権利、生死、Domain の誤りも数える。
usage: chasetab36.py [-nN（N本に1本）] newlangc…      chasetab36.py show 番号"""
import os,sys,subprocess,re,collections,itertools
from concurrent.futures import ThreadPoolExecutor
OP='Option<ptr<N>>'; SM=lambda x:f'{OP}::Some({x})'; NO=OP+'::None'; S='s: ref<read,LifetimeDomain>'
T=f'struct N {{ k: u8, next: {OP} }}\n'; AT=lambda o:f'{{ let t = Array<u8,4> {{ u8(1), u8(2), u8(3), u8(4) }}; loan_read(t) {{ |zz| read(element(array_span(zz), usize({o}))) }} }}'
class Bad(Exception): pass
class Ret(Exception): pass
# 道：(根, 段)。leaf は ptr の名前から文を作る
def at(v,d,leaf,t,i=0):
    if d==0: return leaf(v)
    return f'let m{t}x{i} = {{ let r = ref_from_ptr(read, {v}, s); read(r@next) }}; match m{t}x{i} {{ None => {{ unit }}, Some(n{t}x{i}) => {{ {at(f"n{t}x{i}",d-1,leaf,t,i+1)}unit }}, }}; '
CH={ # 替える物: (文, まねる命令)
 'link を p へ':lambda pa:(at(*pa,lambda x:f'{{ let w = ref_from_ptr(write, {x}, s); store(w@next, {SM("p")}) }}; ','a'),[('link',pa,'p')]),
 'link を o へ':lambda pa:(at(*pa,lambda x:f'{{ let w = ref_from_ptr(write, {x}, s); store(w@next, {SM("o")}) }}; ','a'),[('link',pa,'o')]),
 'link を None へ':lambda pa:(at(*pa,lambda x:f'{{ let w = ref_from_ptr(write, {x}, s); store(w@next, {NO}) }}; ','a'),[('link',pa,None)]),
 '根ごと':lambda pa:(at(*pa,lambda x:f'{{ let w = ref_from_ptr(write, {x}, s); store(w, N {{ k: u8(5), next: {SM("p")} }}) }}; ','a'),[('num',pa,5),('link',pa,'p')]),
 '数':lambda pa:(at(*pa,lambda x:f'{{ let w = ref_from_ptr(write, {x}, s); store(w@k, u8(5)) }}; ','a'),[('num',pa,5)])}
H1='fn hl(x: ptr<N>, y: ptr<N>, '+S+') -> unit { let w = ref_from_ptr(write, x, s); store(w@next, '+SM('y')+') }\nfn hk(x: ptr<N>, '+S+') -> unit { let w = ref_from_ptr(write, x, s); store(w@k, u8(5)) }\nfn rk(x: ptr<N>, '+S+') -> u8 { let w = ref_from_ptr(read, x, s); read(w@k) }\n'
def ctx(cx,a):
    src,op=a; I=lambda c,x,y:[('if',c,x,y)]
    return {'まっすぐ':(src,op),'if の腕':(f'if (c) {{ {src}unit }} else {{ unit }}; ',I(0,op,[])),'else の腕':(f'if (c) {{ unit }} else {{ {src}unit }}; ',I(0,[],op)),
     '2重の腕':(f'if (c) {{ if (e) {{ {src}unit }} else {{ unit }}; unit }} else {{ unit }}; ',I(0,I(1,op,[]),[])),
     '両方の腕':(f'if (c) {{ {src}unit }} else {{ {src}unit }}; ',op),
     'くり返し':(f'let l = loop (ix = u8(0)) {{ if (ix < u8(2)) {{ {src}continue(ix + u8(1)); }} else {{ break ix; }} }}; ',op+op),
     'くり返しの腕':(f'let l = loop (ix = u8(0)) {{ if (ix < u8(2)) {{ if (c) {{ {src}unit }} else {{ unit }}; continue(ix + u8(1)); }} else {{ break ix; }} }}; ',I(0,op+op,[])),
     '残りが早い return':(f'if (c) {{ {src}unit }} else {{ return u8(1); }}; ',I(0,op,[('ret',1)])),
     '替えてから早い return':(f'if (c) {{ {src}return u8(1); }} else {{ unit }}; ',I(0,op+[('ret',1)],[])),
     'match の None の腕':(f'let mm = {{ let r = ref_from_ptr(read, q, s); read(r@next) }}; match mm {{ None => {{ {src}unit }}, Some(nn) => {{ unit }}, }}; ',[('none',op,[])]),
     'match の Some の腕':(f'let mm = {{ let r = ref_from_ptr(read, q, s); read(r@next) }}; match mm {{ None => {{ unit }}, Some(nn) => {{ {src}unit }}, }}; ',[('none',[],op)]),
     'ブロック':(f'let bb = {{ {src}u8(0) }}; ',op)}[cx]
CX=['まっすぐ','if の腕','else の腕','2重の腕','両方の腕','くり返し','くり返しの腕','残りが早い return','替えてから早い return','match の None の腕','match の Some の腕','ブロック']
def post(kind,pa):
    if kind=='5 を書く': return at(*pa,lambda x:f'{{ let w = ref_from_ptr(write, {x}, s); store(w@k, u8(5)) }}; ','b')+'u8(1) ',[('num',pa,5),('ret',1)]
    if kind=='関数に渡して書く': return at(*pa,lambda x:f'hk({x}, s); ','b')+'u8(1) ',[('num',pa,5),('ret',1)]
    if kind=='link を o へ': return at(*pa,lambda x:f'{{ let w = ref_from_ptr(write, {x}, s); store(w@next, {SM("o")}) }}; ','b')+'u8(1) ',[('link',pa,'o'),('ret',1)]
    f='rk({}, s)' if kind=='関数に渡して読む' else '{{ let w = ref_from_ptr(read, {}, s); read(w@k) }}'
    v,d=pa; out=''; cl=''
    for i in range(d): out+=f'let mb{i} = {{ let r = ref_from_ptr(read, {v}, s); read(r@next) }}; match mb{i} {{ None => {{ u8(1) }}, Some(nb{i}) => {{ '; cl+=' }, } '; v=f'nb{i}'
    return out+f.format(v)+cl,[('read',pa)]
PO=['5 を書く','関数に渡して書く','link を o へ','読んで返す','関数に渡して読む']
def call_form(ch,pa):   # 替える所が「呼出し」
    if ch.startswith('link を N') or ch=='根ごと': return None
    y={'link を p へ':'p','link を o へ':'o'}.get(ch); v=(lambda x:f'hl({x}, {y}, s); ') if y else (lambda x:f'hk({x}, s); ')
    return at(*pa,v,'a'),[('link',pa,y)] if y else [('num',pa,5)]
# まねる。ptr は (根, 書けるか)。根は k, n, ok
def val(H,E,pa):
    x=E[pa[0]]
    for _ in range(pa[1]):
        if not H[x[0]]['ok']: raise Bad
        x=H[x[0]]['n']
        if x is None: return None
    return x
def run(ops,H,E,c):
    for o in ops:
        if o[0] in('num','link','read'):
            x=val(H,E,o[1])
            if o[0]=='read':
                if x and not H[x[0]]['ok']: raise Bad
                raise Ret(H[x[0]]['k'] if x else 1)
            if x:
                if not H[x[0]]['ok'] or not x[1]: raise Bad
                if o[0]=='num': H[x[0]]['k']=o[2]
                else: H[x[0]]['n']=None if o[2] is None else E[o[2]]
        elif o[0]=='if': run(o[2] if c[o[1]] else o[3],H,E,c)
        elif o[0]=='none': run(o[1] if val(H,E,('q',1)) is None else o[2],H,E,c)
        elif o[0]=='ret': raise Ret(o[1])
L=[]
def caller(ini,args,st,obs):
    X='xyz'; d=lambda x:'d2' if st=='別の Domain' and x=='x' else 'd'; cl=''
    end=lambda y:f'let e{y} = loan_exclusive_read({d(y)}) {{ |w| destroy({y}, w) }}; deallocate({y}a, erase_slot<N>(e{y})); '
    for j,x in enumerate(X):
        cl+=f'match try_allocate_one<N>() {{ None => {{ {"".join(map(end,X[:j]))}finalize_domain(d); finalize_domain(d2); u8(0) }}, Some(g{x}) => {{ let OneBacking {{ allocation: {x}a, raw: {x}w }} = g{x}; let {x}i = into_slot<N>({x}w); let {x} = loan_read({d(x)}) {{ |s| initialize({x}i, N {{ k: u8(1), next: {NO} }}, s) }}; '
    src=''.join(f'loan_read({d(a)}) {{ |s| let w = ref_from_ptr(write, {a}, s); store(w@next, {SM(b)}) }}; ' for a,b in ini)
    px='x'
    if st=='読むだけ': src+='let xr = loan_read(d) { |s| let r = ref_from_ptr(read, x, s); ptr_from_ref(r) }; '; px='xr'
    dead=st=='終わっている'
    if dead: src+=end('x')
    src+=f'let v0 = loan_read(d) {{ |s| f({", ".join(px if a=="x" else a for a in args)}, c, e, s) }}; '
    k,w=obs
    if k=='ret': src+='let v = v0; '
    elif k=='k': src+=f'let v = loan_read({d(w)}) {{ |s| let w = ref_from_ptr(read, {w}, s); read(w@k) }}; '
    else: src+=f'let v = loan_read({d(w)}) {{ |s| let w = ref_from_ptr(read, {w}, s); match read(w@next) {{ None => {{ u8(1) }}, Some(h) => {{ let w2 = ref_from_ptr(read, h, s); read(w2@k) }}, }} }}; '
    return f'export(c) fn go(c: bool, e: bool) -> u8 {{ let d = lifetime_domain(); let d2 = lifetime_domain(); {cl}{src}let b = {AT("v")}; {"".join(end(x) for x in X if not(dead and x=="x"))}finalize_domain(d); finalize_domain(d2); b '+'}, } '*3+'}\nfn main() -> unit { unit }\n'
def truth(ops,ini,args,st,obs):
    for c in itertools.product((0,1),(0,1)):
        H={x:dict(k=1,n=None,ok=not(x=='x' and st in('終わっている','別の Domain'))) for x in 'xyz'}
        for a,b in ini: H[a]['n']=(b,True)
        E={p:(a,not(a=='x' and st=='読むだけ')) for p,a in zip('pqo',args)}; r=1
        try:
            try: run(ops,H,E,c)
            except Ret as e: r=e.args[0]
            if obs[0]=='ret': v=r
            elif obs[0]=='k': v=H[obs[1]]['k'] if not(st=='終わっている' and obs[1]=='x') else 9
            else:
                h=H[obs[1]]['n']
                if h and not H[h[0]]['ok']: raise Bad
                v=H[h[0]]['k'] if h else 1
            if v>3: return True
        except Bad: return True
    return False
def loops(a,po,pa):   # 使う文は unit で終わる形だけ
    if po in('読んで返す','関数に渡して読む'): return
    b=post(po,pa); use=b[0][:-len('u8(1) ')]; u=b[1][:-1]; I=lambda x,y:[('if',0,x,y)]
    lp=lambda x:f'let l = loop (ix = u8(0)) {{ if (ix < u8(2)) {{ {x}continue(ix + u8(1)); }} else {{ break ix; }} }}; u8(1) '
    yield '使ってから替えるくり返し',lp(use+a[0]),(u+a[1])*2
    yield '腕で使ってから替えるくり返し',lp(f'if (c) {{ {use}unit }} else {{ unit }}; {a[0]}'),(I(u,[])+a[1])*2
    yield '使ってから腕で替えるくり返し',lp(f'{use}if (c) {{ {a[0]}unit }} else {{ unit }}; '),(u+I(a[1],[]))*2
    yield '腕ごとに、使うか替えるくり返し',f'let l = loop (ix = u8(0)) {{ if (ix < u8(3)) {{ if (ix == u8(1)) {{ {a[0]}unit }} else {{ {use}unit }}; continue(ix + u8(1)); }} else {{ break ix; }} }}; u8(1) ',u+a[1]+u
    yield '入れ子のくり返し',lp('let l2 = loop (iy = u8(0)) { if (iy < u8(2)) { '+use+'continue(iy + u8(1)); } else { break iy; } }; '+a[0]),(u*2+a[1])*2
LOOPS=os.environ.get('LOOPS')   # LOOPS=1：くり返しの中で、使ってから替える
INI=[(),(('y','z'),),(('y','x'),),(('z','x'),),(('y','z'),('z','x'))]
def build():
    R=0
    for cx in CX+['呼出し']:
      for ch in CH:
        for p1 in(('q',0),('q',1),('p',0)):
          a=call_form(ch,p1) if cx=='呼出し' else ctx(cx,CH[ch](p1))
          if not a: continue
          for p2 in(('q',1),('q',2),('p',1),('q',0)):
            for po in PO:
              b=post(po,p2)
              if LOOPS:
                  if cx not in('まっすぐ','呼出し'): continue
                  V_=[(n+('・呼出し' if cx=='呼出し' else ''),t,o) for n,t,o in loops(a,po,p2) or ()]
              else: V_=[(cx,a[0]+b[0],a[1]+b[1])]
              for cn,body,ops in V_:
               f=T+H1+f'fn f(p: ptr<N>, q: ptr<N>, o: ptr<N>, c: bool, e: bool, {S}) -> u8 {{ {body}}}\n'
               O=[('ret','x')] if '読' in po else [('k','x'),('k','z'),('next','y')]
               for st in('ふつう','読むだけ','終わっている','別の Domain'):
                 for args in(('x','y','z'),('z','y','x')):
                   for ob in O:
                     if st=='終わっている' and ob==('k','x'): continue
                     R+=1; ini=INI[(R*7+R//5)%5]
                     if st=='終わっている' and any(s_=='x' for s_,_ in ini): continue
                     if st=='別の Domain' and any('x'==s_ for s_,_ in ini): continue
                     L.append((cn,ch,f'{p1[0]}{p1[1]}→{p2[0]}{p2[1]}・{po}',st,truth(ops,ini,args,st,ob),f+caller(ini,args,st,ob)))
build()
VAR=os.environ.get('VAR')   # SUM：Option の代わりに自前の直和。REF：q を ptr でなく ref<write,N> で受ける
if VAR=='SUM':
    f=lambda t:t.replace(OP+'::Some(','Lk::To(').replace(OP+'::None','Lk::Non').replace(OP,'Lk').replace('None =>','Non =>').replace('Some(n','To(n').replace('Some(h)','To(h)')
    def g(t):
        u=f(t); i=u.index('export(c)'); h=re.sub(r'(match try_allocate_one<N>\(\) \{ )Non =>',r'\1None =>',u[i:]); return 'sum Lk { Non, To(ptr<N>), }\n'+u[:i]+h
    L=[(*x[:5],g(x[5])) for x in L]
if VAR=='REF':
    def g(t):
        i=t.index('fn f(p'); j=t.index('export(c)'); b=t[i:j].replace('ref_from_ptr(write, q, s)','q').replace('ref_from_ptr(read, q, s)','q').replace('q: ptr<N>','q: ref<write,N>')
        if re.search(r'h[lk]\(q,|rk\(q,',b): return
        c=re.sub(r'f\((\w+), (\w+), (\w+), c, e, s\)',r'{ let qq = ref_from_ptr(write, \2, s); f(\1, qq, \3, c, e, s) }',t[j:]); return t[:i]+b+c
    L=[(*x[:5],u) for x in L if (u:=g(x[5]))]
if __name__=='__main__':
    A=sys.argv[1:]
    if A[0]=='show': x=L[int(A[1])]; print('#',*x[:5]); print(x[5]); sys.exit()
    n=int(A.pop(0)[2:]) if A[0][:2]=='-n' else 1; X=list(enumerate(L))[::n]; base=None
    print(len(X),'本、悪',sum(x[4] for _,x in X))
    def one(K,x): q=subprocess.run([K,'--check','/dev/stdin'],input=x[5],capture_output=True,text=True); m=re.search(r'\[([A-Z0-9-]+)\]',q.stderr); return q.returncode,m and m[1]
    for K in A:
        with ThreadPoolExecutor(4) as e: R=list(e.map(lambda z:one(K,z[1]),X))
        print(K,dict(collections.Counter(('悪' if x[4] else '良',m or '受理') for (_,x),(r,m) in zip(X,R)).most_common(10)))
        if base: print('  最初の版より：失う良',sum(1 for (_,x),u,w in zip(X,base,R) if u[0]==0 and w[0] and not x[4]),'新しい良',sum(1 for (_,x),u,w in zip(X,base,R) if u[0] and w[0]==0 and not x[4]))
        base=base or R; h=[(i,x) for (i,x),(r,m) in zip(X,R) if r==0 and x[4]]; print('  !!! 誤受理',len(h)); 
        for c_ in(0,1,2,3): 
            if h: print('    ',dict(collections.Counter(x[c_] for _,x in h).most_common(14)))
        print('    ',[i for i,_ in h][:12])
