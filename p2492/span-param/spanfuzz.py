"""関数へ渡した範囲の乱数。Pythonの評価器で値と範囲外を決め、受理した例は全部nativeで答えを比べる。
python3 spanfuzz.py 開始 終了 newlangc [J=並列] [NATIVE=1]"""
import random,sys,os,subprocess,collections,concurrent.futures as cf
class Out(Exception): pass
W='write'; 
class P:
    def __init__(s,seed):
        s.r=random.Random(seed); s.n=0
        r=s.r; s.kinds=[r.choice(['span','span','opt','ref']) for _ in range(r.choice([1,2,2,3]))]
        s.helper=[s.body(['span','span'],2,False)] if r.random()<.6 else []
        s.main=s.body(s.kinds,r.randint(4,9),True)
    def nm(s,p='v'): s.n+=1; return f'{p}{s.n}'
    def body(s,kinds,n,top):
        r=s.r; vals=['n']; spans=[]; out=[]
        for i,k in enumerate(kinds):
            if k=='span': spans.append(f'p{i}')
        # refは範囲に、Optionは match の中だけ
        ops=[]
        for i,k in enumerate(kinds):
            if k=='ref': ops.append(('arr',f'a{i}',i)); spans.append(f'a{i}')
        def block(m,vals,spans,depth):
            vals=list(vals); spans=list(spans); o=[]
            for _ in range(m):
                c=r.random(); S=r.choice(spans) if spans else None
                if c<.09 and depth<2 and any(k=='opt' for k in kinds):
                    i=r.choice([i for i,k in enumerate(kinds) if k=='opt']); b=s.nm('s')
                    o.append(('match',i,b,block(r.randint(1,3),vals,spans+[b],depth+1)))
                elif not S: continue
                elif c<.33: o.append(('store',S,r.choice([0,0,1,2]),r.choice(vals+[1,2,99,99]),r.random()<.9))
                elif c<.58: v=s.nm(); o.append(('read',v,S,r.choice([0,0,1,2]),r.choice([0,1,3]),r.random()<.95)); vals.append(v)
                elif c<.68: o.append(('use',r.choice(vals[-2:])))
                elif c<.80: o.append(('guse',r.choice(vals[-2:]),r.choice([4,4,4,4,5]),block(r.randint(0,2),vals,spans,depth+1) if depth<2 else []))
                elif c<.88 and depth<2: b=s.nm('s'); o.append(('sub',b,S,r.choice([0,1,2]),r.random()<.95,block(r.randint(1,3),vals,spans+[b],depth+1)))
                elif c<.94 and top and s.helper: v=s.nm(); o.append(('call',v,S,r.choice(spans))); vals.append(v)
                elif depth<2: o.append(('if',r.choice(vals),r.choice([1,2,99]),block(r.randint(1,2),vals,spans,depth+1),block(r.randint(0,2),vals,spans,depth+1)))
            return o
        return ops+block(n,vals,spans,0)
    # 文字にする
    def src(s,ops,ind='  '):
        t=''
        L=lambda v:v if isinstance(v,str) else f'usize({v})'
        for o in ops:
            k=o[0]
            if k=='arr': t+=f'{ind}let {o[1]} = array_span(p{o[2]});\n'
            elif k=='store':
                c=f'store(element({o[1]}, usize({o[2]})), {L(o[3])});'
                t+=ind+(f'if (usize({o[2]}) < len({o[1]})) {{ {c} unit }} else {{ unit }};\n' if o[4] else c+'\n')
            elif k=='read':
                e=f'read(element({o[2]}, usize({o[3]})))'
                t+=f'{ind}let {o[1]} = '+(f'if (usize({o[3]}) < len({o[2]})) {{ {e} }} else {{ usize({o[4]}) }};\n' if o[5] else e+';\n')
            elif k=='use': t+=f'{ind}see(read(element(xs, {o[1]})));\n'
            elif k=='guse': t+=f'{ind}if ({o[1]} < usize({o[2]})) {{\n{s.src(o[3],ind+"  ")}{ind}  see(read(element(xs, {o[1]}))); unit }} else {{ unit }};\n'
            elif k=='sub':
                g=f'usize({o[3]}) <= len({o[2]})' if o[4] else f'usize({o[3]}) <= usize(2)'
                t+=f'{ind}if ({g}) {{ let {o[1]} = subspan({o[2]}, usize({o[3]}), len({o[2]}) - usize({o[3]}));\n{s.src(o[5],ind+"  ")}{ind}  unit }} else {{ unit }};\n'
            elif k=='call': t+=f'{ind}let {o[1]} = h({o[2]}, {o[3]}, xs, n);\n'
            elif k=='match': t+=f'{ind}match p{o[1]} {{ None => {{ unit }}, Some({o[2]}) => {{\n{s.src(o[3],ind+"  ")}{ind}  unit }}, }};\n'
            elif k=='if': t+=f'{ind}if ({o[1]} == usize({o[2]})) {{\n{s.src(o[3],ind+"  ")}{ind}  unit }} else {{\n{s.src(o[4],ind+"  ")}{ind}  unit }};\n'
        return t
    # 評価。範囲は (配列, 始め, 長さ)
    def ev(s,ops,env,ps,mem):
        val=lambda v:env[v] if isinstance(v,str) else v
        def at(S,i):
            a,b,n=env[S]
            if i>=n: raise Out()
            return a,b+i
        for o in ops:
            k=o[0]
            if k=='arr': env[o[1]]=ps[o[2]]
            elif k=='store':
                if not o[4] or o[2]<env[o[1]][2]: a,i=at(o[1],o[2]); mem[a][i]=val(o[3])
            elif k=='read':
                if o[5] and not o[3]<env[o[2]][2]: env[o[1]]=o[4]
                else: a,i=at(o[2],o[3]); env[o[1]]=mem[a][i]
            elif k=='use':
                if env[o[1]]>=4: raise Out()
            elif k=='guse':
                if env[o[1]]<o[2]:
                    s.ev(o[3],env,ps,mem)
                    if env[o[1]]>=4: raise Out()
            elif k=='sub':
                a,b,n=env[o[2]]
                if (o[3]<=n) if o[4] else True:
                    if o[3]>n: raise Out()
                    env[o[1]]=(a,b+o[3],n-o[3]); s.ev(o[5],env,ps,mem)
            elif k=='call': env[o[1]]=s.run(s.helper[0],[env[o[2]],env[o[3]]],env['n'],mem)
            elif k=='match':
                if ps[o[1]] is not None: env[o[2]]=ps[o[1]]; s.ev(o[3],env,ps,mem)
            elif k=='if': s.ev(o[3] if env[o[1]]==o[2] else o[4],env,ps,mem)
    def ret(s,ops): 
        v=[o[1] for o in ops if o[0] in('read','call')]; return v[-1] if v else 'n'
    def run(s,ops,ps,n,mem):
        env={'n':n}
        for i,p in enumerate(ps): env[f'p{i}']=p
        s.ev(ops,env,ps,mem); return env[s.ret(ops)]
    def build(s):
        r=s.r
        T={'span':'span<write,usize>','opt':'Option<span<write,usize>>','ref':'ref<write,Array<usize,3>>'}
        G='  let lx = len(xs); assert(usize(3) < lx);\n'
        t='fn see(x: u8) -> unit { unit }\n'
        if s.helper: t+='fn h(p0: span<write,usize>, p1: span<write,usize>, xs: span<read,u8>, n: usize) -> usize {\n'+G+s.src(s.helper[0])+f'  {s.ret(s.helper[0])}\n}}\n'
        t+='fn f('+', '.join(f'p{i}: {T[k]}' for i,k in enumerate(s.kinds))+', xs: span<read,u8>, n: usize) -> usize {\n'+G+s.src(s.main)+f'  {s.ret(s.main)}\n}}\n'
        sizes={'a':3,'b':r.choice([0,1,2,5]),'c':3}; mem={}; m=''
        for a,z in sizes.items():
            mem[a]=[r.choice([0,1,2,3,7]) for _ in range(z)]
            m+=f'  let {a} = Array<usize,{z}>{{'+', '.join(f'usize({v})' for v in mem[a])+'};\n'
        m+='  let xs = Array<u8,4>{u8(1), u8(2), u8(3), u8(4)};\n'
        bad=False
        for c in range(r.randint(1,3)):
            same=r.random()<.5; ps=[]; ar=[]
            for i,k in enumerate(s.kinds):
                a='a' if same else r.choice('ac') if k=='ref' else r.choice('abc'); z=sizes[a]
                if k=='opt' and r.random()<.3: ps.append(None); ar.append('Option<span<write,usize>>::None'); continue
                if k=='ref': ps.append((a,0,z)); ar.append('r'+a); continue
                b=r.randint(0,z) if r.random()<.5 else 0; n=r.randint(0,z-b) if r.random()<.5 else z-b
                e=f'array_span(r{a})' if (b,n)==(0,z) else f'subspan(array_span(r{a}), usize({b}), usize({n}))'
                ps.append((a,b,n)); ar.append(e if k=='span' else f'Option<span<write,usize>>::Some({e})')
            n=r.choice([0,1,2,3,99])
            m+=f'  let w{c} = loan_write(a) {{ |ra| loan_write(b) {{ |rb| loan_write(c) {{ |rc| loan_read(xs) {{ |x| f({", ".join(ar)}, array_span(x), usize({n})) }} }} }} }};\n'
            if not bad:
                try: m+=f'  assert(w{c} == usize({s.run(s.main,ps,n,mem)}));\n'
                except Out: bad=True
        return t+'fn main() -> unit {\n'+m+'  unit\n}\n',bad
def job(a):
    seed,N=a; src,bad=P(seed).build(); b=f'{D}/{os.getpid()}'; open(b+'.nl','w').write(src)
    p=subprocess.run([N,b+'.nl'],capture_output=True,text=True,timeout=120)
    if p.returncode:
        code=p.stderr.split('[')[1].split(']')[0] if '[' in p.stderr else 'CRASH'
        return seed,'bad' if bad else 'good',code
    if bad: return seed,'bad','ACCEPT'
    if NATIVE:
        open(b+'.c','w').write(p.stdout)
        g=subprocess.run(['gcc-14','-std=c17','-O1','-Wall','-Wextra','-Werror','-fsanitize=address,undefined',b+'.c','-o',b+'.x'],capture_output=True)
        if g.returncode: return seed,'good','CC'
        if subprocess.run([b+'.x'],capture_output=True).returncode: return seed,'good','WRONG'
    return seed,'good','OK'
D='/tmp/w/r'; NATIVE=os.environ.get('NATIVE','1')=='1'
if __name__=='__main__':
    if sys.argv[1]=='show': print(P(int(sys.argv[2])).build()[0]); sys.exit()
    c=collections.Counter(); ex={}
    with cf.ProcessPoolExecutor(int(os.environ.get('J','4'))) as e:
        for s,k,o in e.map(job,[(i,sys.argv[3]) for i in range(int(sys.argv[1]),int(sys.argv[2]))],chunksize=8): c[k,o]+=1; ex.setdefault((k,o),s)
    for k,n in c.most_common(): print(n,*k,'例',ex[k])
