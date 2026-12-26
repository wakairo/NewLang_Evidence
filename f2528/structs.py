# struct（中身は usize と u16 と byte）の配列の要素へ、参照・範囲越しに書く乱数。答えはPythonが同じ順に動かして決める。
# 受理した物は main から呼んだC17をASan/UBSanで動かし、最後の値も照合する（違えば終わらない）。 python3 structs.py 開始 終了 newlangc   SEC=秒
import sys,random,subprocess,collections,tempfile,os,time
from concurrent.futures import ThreadPoolExecutor
class Bad(Exception): pass
def gen(seed):
    r=random.Random(seed); n=[0]; H='struct Ct { v: usize, h: u16, b: byte }\nfn see(x: u8) -> unit { unit }\nfn same(c: bool) -> unit { loop (k = u8(0)) { if (c) { break unit; } else { continue(k); } } }\n'
    def nm(p): n[0]+=1; return f'{p}{n[0]}'
    fns=[]
    def num(I):
        return (r.choice(I),) if I and r.random()<.35 else r.choice([0,1,2,3,3,99])
    val=lambda e,x:e[x[0]] if isinstance(x,tuple) else x
    tx=lambda x:x[0] if isinstance(x,tuple) else f'usize({x})'
    def wr(e,s,i,k):
        if i>=len(e[s]): raise Bad
        e[s][i][:]=k
    def stm(S,I,d):   # S: spans over arrays of Ct; I: usize names
        u=r.random(); s=r.choice(S)
        i=r.choice(I) if I and r.random()<.3 else None; k=r.randrange(3)
        G=(f'if ({i} < len({s})) {{ ',' } else { unit };') if i else ('',';'); it=i or f'usize({k})'
        iv=lambda e:e[i] if i else k
        ok=lambda e:not i or e[i]<len(e[s])
        if u<.3:
            a,b=num(I),r.choice([1,2,7,300,65535]); c=r.randrange(256)
            z=r.choice(['store','replace']) ; p='let %s = '%nm('o') if z=='replace' and not i else ''
            q=f'{z}(element({s}, {it}), Ct {{ v: {tx(a)}, h: u16({b}), b: byte(u8({c})) }})'
            if z=='replace' and i: q='let %s = %s; unit'%(nm('o'),q)
            return G[0]+p+q+G[1],(lambda e:ok(e) and wr(e,s,iv(e),[val(e,a),b,c])),None
        if u<.45:
            j=r.choice([x for x in range(3)]); s2=r.choice(S)
            def f(e):
                if ok(e): x,y=e[s][iv(e)],e[s2][j]; t=list(x); x[:]=list(y); 
                if ok(e): y[:]=t if x is not y else y
            def f(e):
                if not ok(e): return
                x,y=e[s][iv(e)],e[s2][j]
                if x is not y: x[:],y[:]=list(y),list(x)
            return G[0]+f'swap(element({s}, {it}), element({s2}, usize({j})))'+G[1],f,None
        if u<.62:
            m,q=nm('m'),nm('q'); w=r.random()
            def f(e): e[q]=e[s][k][0] if w<.6 else e[s][k][1] if w<.8 else e[s][k][2]
            t={0:f'{m}@v',1:f'usize({m}@h)',2:f'usize(u8({m}@b))'}[0 if w<.6 else 1 if w<.8 else 2]
            return f'let {m} = read(element({s}, usize({k}))); let {q} = {t};',f,q
        if u<.72 and I:
            q=nm('c'); a=r.choice(I); lim=r.choice([255,254,65535,256]); ty='u8' if lim<65535 else 'u16'; b=r.choice(I); two=r.random()<.5
            def f(e):
                if two:
                    e[q]=0
                    if e[a]<=e[b]<=lim: e[q]=e[a]; 
                elif e[a]<=lim: e[q]=e[a]
                else: e[q]=0
                if e[q]>(255 if ty=='u8' else 65535): raise Bad
            f.lim=lim
            c=f'if ({a} <= {b}) {{ if ({b} <= usize({lim})) {{ usize({ty}({a})) }} else {{ usize(0) }} }} else {{ usize(0) }}' if two else f'if ({a} <= usize({lim})) {{ usize({ty}({a})) }} else {{ usize(0) }}'
            return f'let {q} = {c};',f,q
        if u<.86 and d:
            c=r.choice(['c','not']); A=blk(S,I,d-1,2)[0:2]; B=blk(S,I,d-1,r.choice([0,1,2]))[0:2]
            return f'if (c) {{ {A[0]} unit }} else {{ {B[0]} unit }};',(lambda e:(A if e['c'] else B)[1](e)),None
        if u<.95 and d and len(fns)<2:
            m=nm('g'); fns.append(None); z=len(fns)-1; q=r.choice(S); b=blk(['x','y'],['i'],0,r.choice([1,2,2]))
            fns[z]=f'fn {m}(x: span<write,Ct>, y: span<write,Ct>, i: usize, c: bool) -> unit {{ if (len(x) == usize(3)) {{ if (len(y) == usize(3)) {{ {b[0]} unit }} else {{ unit }} }} else {{ unit }} }}\n'
            a=num(I)
            def f(e):
                if len(e[s])==3==len(e[q]): b[1]({'x':e[s],'y':e[q],'i':val(e,a),'c':e['c']})
            return f'{m}({s}, {q}, {tx(a)}, c);',f,None
        q=nm('p'); return f'let {q} = {tx(num([]))};'.replace('usize(99)','usize(2)'),(lambda e,q=q:None),None
    def blk(S,I,d,k):
        T=[];F=[];I=list(I)
        for _ in range(k):
            t,f,q=stm(S,I,d); T.append(t);F.append(f)
            if q: I.append(q)
        def run(e):
            for f in F: f(e)
        return ' '.join(T),run,I
    b,f,I=blk(['x','y'],['i'],2,r.choice([2,3,4,5,6]))
    refs=r.random()<.8; W=[]
    for _ in range(60):   # every initial content that the callee must allow
        c0=[[r.choice([0,3,99,99]),r.choice([1,9]),r.randrange(4)] for _ in range(6)]; W.append((c0,r.random()<.5,r.choice([0,1,2,3,99]),r.random()<.5))
    def sink_ok(g,every=True):
        for z,al,iv,c in W:
            if al and not every: continue
            a=[list(q) for q in z[:3]]; e={'x':a,'y':a if al else [list(q) for q in z[3:]],'i':iv,'c':c}
            try:
                f(e)
                if g(e)>=4: return False
            except Bad: return False
        return True
    PL=[(s,k) for s in 'xy' for k in range(3)]; SF=[p for p in PL if sink_ok(lambda e:e[p[0]][p[1]][0])]
    s,k=r.choice(SF) if SF and r.random()<.75 else r.choice(PL); fin=r.random() if not SF else r.random()*.8
    if fin<.7 or len(I)<2: E=f'let ze = read(element({s}, usize({k}))); see(read(element(t, ze@v)));'; ix=lambda e:e[s][k][0]
    else: q=r.choice(I[1:]); E=f'see(read(element(t, {q})));'; ix=lambda e:e[q]
    al=r.random()<.4
    sep=refs; P='x: span<write,Ct>, y: span<write,Ct>' ; pre='if (len(x) == usize(3)) { unit } else { return unit; }; if (len(y) == usize(3)) { unit } else { return unit; };'
    if refs: P='xr: ref<write,Array<Ct,3>>, yr: ref<write,Array<Ct,3>>'; pre='let x = array_span(xr); let y = array_span(yr);'; X='p'
    elif r.random()<.5: sep=True; P='xr: ref<write,Array<Ct,3>>, y: span<write,Ct>'; pre='let x = array_span(xr); if (len(y) == usize(3)) { unit } else { return unit; };'; X='p'
    else: X='array_span(p)'
    st=[[r.randrange(4),r.choice([1,9]),r.randrange(4)] for _ in range(6)]; iv=r.choice([0,1,2,3]); c=r.random()<.5
    def world(al): a=[list(z) for z in st[:3]]; b=[list(z) for z in st[3:]]; return a,(a if al else b),b
    def ex(al,iv,c):
        a,y,b=world(al); e={'x':a,'y':y,'i':iv,'c':c}
        try:
            f(e)
            if ix(e)>=4: raise Bad
        except Bad: return None
        return a
    arr=lambda z:'Array<Ct,3>{'+', '.join(f'Ct {{ v: usize({a}), h: u16({q}), b: byte(u8({w})) }}' for a,q,w in z)+'}'
    res=ex(al,iv,c); anyb=res is None or not sink_ok(ix,not sep)
    body=f'fn f({P}, i: usize, c: bool, t: span<read,u8>) -> unit {{ {pre} if (len(t) == usize(4)) {{ unit }} else {{ return unit; }}; {b} {E} unit }}\n'
    post='' if res is None else ' '.join(f'let e{i} = loan_read(a) {{ |p| read(element(array_span(p), usize({i}))) }}; same(e{i}@v == usize({z[0]})); same(e{i}@h == u16({z[1]})); same(u8(e{i}@b) == u8({z[2]}));' for i,z in enumerate(res))
    ma=f'fn main() -> unit {{ let a = {arr(st[:3])}; let b = {arr(st[3:])}; let u = Array<u8,4>{{u8(1),u8(2),u8(3),u8(4)}}; loan_read(u) {{ |t| loan_write(a) {{ |p| loan_write(b) {{ |q| f({X}, {("p" if al else "q") if refs else "array_span("+("p" if al else "q")+")"}, usize({iv}), {"true" if c else "false"}, array_span(t)) }} }} }}; POST unit }}\n'
    return seed,H+''.join(fns)+body+ma.replace('POST',''),H+''.join(fns)+body+ma.replace('POST',post),anyb
# unsafe: この呼出しが危険か、関数がほかの引数で危険（定義が断る）。ref どうし・ref と span の重なりだけが理由で、この呼出しは安全なら safe（呼出しごとに確かめる）
def one(a):
    K,j=a; s,t,t2,bad=j
    with tempfile.TemporaryDirectory() as d:
        w=lambda x:open(d+'/i.nl','w').write(x)
        w(t); q=subprocess.run([K,'--check',d+'/i.nl'],capture_output=True,text=True)
        if q.returncode: return s,bad,q.stderr[q.stderr.find('['):q.stderr.find(']')+1] if q.returncode==3 else 'EXIT%d'%q.returncode,t
        if bad: return s,bad,'!!! accepted',t
        q=subprocess.run([K,'--emit-c17-to',d+'/o.c',d+'/i.nl'],capture_output=True,text=True)
        if q.returncode: return s,bad,'C17 refuses '+q.stderr[q.stderr.find('['):q.stderr.find(']')+1],t
        # final values: assert proves or aborts; build without assert when the checker cannot prove it
        w(t2); q=subprocess.run([K,'--emit-c17-to',d+'/o2.c',d+'/i.nl'],capture_output=True,text=True); o='/o2.c' if not q.returncode else '/o.c'
        q=subprocess.run(['gcc-14','-std=c17','-O1','-w','-fsanitize=address,undefined','-fno-sanitize-recover',d+o,'-o',d+'/x'],capture_output=True,text=True)
        if q.returncode: return s,bad,'!!! cc '+q.stderr[:200],t
        try: q=subprocess.run([d+'/x'],capture_output=True,text=True,timeout=3)   # same は値が違うと終わらない
        except subprocess.TimeoutExpired: return s,bad,'!!! value differs',t2
        return s,bad,('ok '+('values' if o=='/o2.c' else 'run')) if not q.returncode else '!!! run %d '%q.returncode+q.stderr[:200],t2
if __name__=='__main__':
    a,b,K=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]; T=time.time()+float(os.environ.get('SEC','50')); C=collections.Counter(); last=a
    with ThreadPoolExecutor(4) as x:
        for q in range(a,b,64):
            if time.time()>T: break
            for s,bad,v,t in x.map(one,[(K,gen(i)) for i in range(q,min(b,q+64))]):
                C['unsafe' if bad else 'safe',v[:44]]+=1
                if '!!!' in v or 'EXIT' in v: print(s,v); print(t)
            last=min(b,q+64)
    print('seeds',a,last); [print('  ',*k,n) for k,n in C.most_common(14)]
