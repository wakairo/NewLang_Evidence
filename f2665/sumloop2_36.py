"""くり返しで、持ち主を運ぶ2つの変種 A、B と、運ばない C を取り替える乱数（#2596、P本線）。正解は条件4通りをまねて動かして付ける。
周ごとに腕で：そのまま、付け替え、n を替える、k を書く、終えて C、忘れて C、2つ目の持ち主と取り替える、break、continue。後で n・k・C の数を番号に使う、前の ptr。
usage: sumloop2_36.py 種 本数 newlangc…    sumloop2_36.py show 種"""
import sys,random,re,subprocess,collections
from concurrent.futures import ThreadPoolExecutor
import sumown36 as M
class Bad(Exception): pass
IX=M.IX; OPEN='let O { r, a: l, d, n } = o; '; 
def act(R,v):
    k=R.choice(['keep','flip','flip','n','ni','k','end','end','lose','two','old'] if v!='C' else ['keep','keep','num','numi','idx']); 
    if k in('lose','two','old') and R.random()<.75: k='flip'
    return k,R.choice((0,1,2,3,9)),R.choice('AB')
def gen(R):
    st=R.choice(['ABC']*7+['AB','AC','AA']); arms={v:[act(R,v) for _ in(0,1)]+[R.choice(['none','none','e','i1'])] for v in'ABC'}
    return st,arms,R.randint(0,4),R.choice(['let','let','fn']),{v:R.choice(['end']*7+['n','k','lose' if R.random()<.3 else 'end']) for v in'AB'},R.choice(['u']*7+['idx']),R.choice([0]*8+[1]),R.choice(['cont','cont','brk'])
def text(c):
    st,arms,N,form,aft,cidx,old,ex=c
    S={'AB':'if (c) { close(b); G::A(a) } else { close(a); G::B(b) }','AA':'if (c) { close(b); G::A(a) } else { close(b); G::B(a) }','A':'{ close(b); G::A(a) }','ABC':'if (c) { close(b); G::A(a) } else { if (e) { close(a); G::B(b) } else { close(a); close(b); G::C(u8(3)) } }','AC':'if (c) { close(b); G::A(a) } else { close(a); close(b); G::C(u8(3)) }','C':'{ close(a); close(b); G::C(u8(3)) }'}[st]
    def one(v,x):
        k,w,t=x
        if v=='C': return {'keep':'G::C(v)','num':f'G::C(u8({w}))','numi':'G::C(i)','idx':'{ let z = '+IX%'v'+'; G::C(v) }'}[k]
        o='O { r: r, a: l, d: d, n: %s }'; f='B' if v=='A' else 'A'
        return {'keep':f'G::{v}(o)','flip':f'G::{f}(o)','n':f'{{ {OPEN}G::{t}({o%f"u8({w})"}) }}','ni':f'{{ {OPEN}G::{t}({o%"i"}) }}','k':f'{{ {OPEN}loan_read(d) {{ |s| let w = ref_from_ptr(write, r, s); store(w@k, u8({w})) }}; G::{t}({o%"n"}) }}',
          'end':f'{{ close(o); G::C(u8({w})) }}','lose':f'G::C(u8({w}))','two':f'{{ close(o); G::{f}(o) }}','old':f'{{ {OPEN}let y = loan_read(d) {{ |s| let w = ref_from_ptr(read, pr, s); read(w@k) }}; G::{t}({o%"n"}) }}'}[k]
    def arm(v):
        x,y,q=arms[v]; X=one(v,x)
        return X if q=='none' else f'if ({"e" if q=="e" else "i == u8(1)"}) {{ {X} }} else {{ {one(v,y)} }}'
    mt=f'match x {{ A(o) => {{ {arm("A")} }}, B(o) => {{ {arm("B")} }}, C(v) => {{ {arm("C")} }}, }}'
    step='continue(i + u8(1), y);' if ex=='cont' else 'if (e && i == u8(1)) { break y; } else { continue(i + u8(1), y); }'
    lp=f'loop (i = u8(0), x = g) {{ if (i < u8({N})) {{ let y = {mt}; {step} }} else {{ break x; }} }}'
    fin=lambda k:{'end':'close(o); u8(1)','n':f'{OPEN}let z = {IX%"n"}; close(O {{ r: r, a: l, d: d, n: n }}); z','k':f'{OPEN}let y = loan_read(d) {{ |s| let w = ref_from_ptr(read, r, s); read(w@k) }}; let z = {IX%"y"}; close(O {{ r: r, a: l, d: d, n: n }}); z','lose':'u8(1)'}[k]
    use=any(x[0]=='old' for v in'AB' for x in arms[v][:2]); P=', pr: ptr<N>' if use else ''
    body=f'let g = {S}; '+(f'let h = {lp}; ' if form=='let' else f'let h = lo(g, c, e{", pr" if use else ""}); ')+f'match h {{ A(o) => {{ {fin(aft["A"])} }}, B(o) => {{ {fin(aft["B"])} }}, C(v) => {{ {IX%"v" if cidx=="idx" else "v"} }}, }}'
    pre='let O { r: pr, a: pa, d: pd, n: pn } = a; let a = O { r: pr, a: pa, d: pd, n: pn }; '.replace('let a =','let a1 =') if use else ''
    if use: body=pre+body.replace('(a)','(a1)')
    s=M.go('C2:'+body)
    return s.replace('export(c)',f'fn lo(g: G, c: bool, e: bool{P}) -> G {{ {lp} }}\nexport(c)') if form=='fn' else s
def bad(c):
    st,arms,N,form,aft,cidx,old,ex=c
    for C in(0,1):
        for E in(0,1):
            try:
                a={'id':'a','n':1,'k':1}; b={'id':'b','n':9,'k':9}
                x={'AB':('A',a) if C else ('B',b),'AA':('A',a) if C else ('B',a),'A':('A',a),'ABC':('A',a) if C else ('B',b) if E else ('C',3),'AC':('A',a) if C else ('C',3),'C':('C',3)}[st]
                def ix(z):
                    if z>3: raise Bad
                for i in range(N):
                    v,o=x; p,q,w=arms[v]; k,z,t=p if w=='none' or (E if w=='e' else i==1) else q
                    if v=='C':
                        if k=='idx': ix(o)
                        x=('C',{'keep':o,'idx':o,'num':z,'numi':i}[k])
                    elif k=='flip': x=('B' if v=='A' else 'A',o)
                    elif k=='n': o['n']=z; x=(t,o)
                    elif k=='ni': o['n']=i; x=(t,o)
                    elif k=='k': o['k']=z; x=(t,o)
                    elif k=='end': x=('C',z)
                    elif k in('lose','two'): raise Bad
                    elif k=='old':
                        if o['id']!='a': raise Bad
                        x=(t,o)
                    if ex=='brk' and E and i==1: break
                v,o=x
                if v=='C':
                    if cidx=='idx': ix(o)
                elif aft[v]=='lose': raise Bad
                elif aft[v]!='end': ix(o[aft[v]])
            except Bad: return True
    return False
def prog(i): return text(gen(random.Random(i)))
if __name__=='__main__':
    if sys.argv[1]=='show': c=gen(random.Random(int(sys.argv[2]))); print('//','悪' if bad(c) else '良',c); print(text(c)); sys.exit()
    S,N=int(sys.argv[1]),int(sys.argv[2]); X=[(i,bad(c),text(c)) for i in range(S,S+N) for c in[gen(random.Random(i))]]; base=None; print(N,'本、悪',sum(x[1] for x in X))
    def one(K,s): q=subprocess.run([K,'--check','/dev/stdin'],input=s,capture_output=True,text=True); m=re.search(r'\[([A-Z0-9-]+)\]',q.stderr); return q.returncode,m and m[1]
    for K in sys.argv[3:]:
        with ThreadPoolExecutor(4) as e: R=list(e.map(lambda x:one(K,x[2]),X))
        print(K,collections.Counter(('悪' if x[1] else '良',m or '受理') for x,(r,m) in zip(X,R)).most_common(14)); print('  !!! 誤受理',[x[0] for x,(r,m) in zip(X,R) if r==0 and x[1]][:12])
        if base: print('  失う良',[x[0] for x,u,w in zip(X,base,R) if u[0]==0 and w[0] and not x[1]][:8],'新しい良',sum(u[0]!=0 and w[0]==0 and not x[1] for x,u,w in zip(X,base,R)))
        base=base or R; ex={}; [ex.setdefault(m,x[0]) for x,(r,m) in zip(X,R) if r and not x[1]]; print('  断る良の例',ex)
