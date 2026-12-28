"""要約（#2596）を、今の検査に頼らず確かめる。関数を乱数で作り、--audit-summaries の要約だけを読んで、
「書いてない所は元のまま」「関係は成り立つ」を実行時の assert にし、生成Cを動かす。止まったら要約の誤り。
python3 direct.py newlangc 本数 [種]     直接に渡す形と、間に1つ関数を挟む形。引数の値は1本につき4組
python3 direct.py newlangc 本数 種 --strong   見つける力：本物の要約に、無い約束を1つ足す（全部で止まるべき、とは限らない）
--wide を足すと、どの関数も、広い探し方（PR 2593）で検査し直して初めて通る形になる"""
import sys,random,json,subprocess,tempfile,collections
from concurrent.futures import ProcessPoolExecutor
D='''struct P { i: usize, j: usize }
struct Q { p: P, k: usize }
sum V { A(usize), B, }
'''
SIG='a: ref<write,Q>, b: ref<write,P>, d: span<write,usize>, v: ref<write,V>, n: usize, m: usize'
# 今までの探し方だけでは断る1文（PR 2593）。要約が、検査し直した方の物になる
WIDE='let wa = n < usize(5); let wb = m < usize(3); let wc = if (wb) { wa } else { wb }; let wz = if (wc) { n + usize(1) } else { usize(0) }; ' if '--wide' in sys.argv else ''
LV=['a@p@i','a@p@j','a@k','b@i','b@j']
class G:
    def __init__(s,r,prev): s.r,s.prev,s.c=r,prev,0
    def nm(s): s.c+=1; return f't{s.c}'
    def at(s,vs): return s.r.choice(vs+['n','m',f'usize({s.r.randrange(6)})'])
    def cond(s,vs): x=s.at(vs); return f'{x} {s.r.choice(["<","==","<="])} {s.at(vs)}'
    def ret(s,vs):
        return s.at(vs)
    def lv(s,x):          # 欄を1つずつ束縛してたどる
        p=x.split('@'); out='';e=p[0]
        for f in p[1:]:
            t=s.nm(); out+=f'let {t} = {e}@{f}; '; e=t
        return out,e
    def block(s,vs,d,loop=False):
        vs=list(vs); o=''
        for _ in range(s.r.randrange(1,4)):
            k=s.r.randrange(12)
            if k<3: p,e=s.lv(s.r.choice(LV)); o+=f'{p}store({e}, {s.at(vs)}); '
            elif k==3: p,e=s.lv(s.r.choice(LV)); t=s.nm(); o+=f'{p}let {t} = read({e}); '; vs.append(t)
            elif k==4: p,e=s.lv(s.r.choice(LV)); t=s.nm(); o+=f'{p}let {t} = replace({e}, {s.at(vs)}); '; vs.append(t)
            elif k==5: x=s.at(vs); o+=f'if ({x} < len(d)) {{ store(element(d, {x}), {s.at(vs)}); }} else {{ unit }}; '
            elif k==6: o+=f'store(v, {s.r.choice(["V::B","V::A("+s.at(vs)+")"])}); '
            elif k==7: t=s.nm(); o+=f'match v {{ A({t}) => {{ store({t}, {s.at(vs)}); unit }}, B => {{ unit }}, }}; '
            elif k==8: p,e=s.lv(s.r.choice(LV[:3])); q,f=s.lv(s.r.choice(LV[3:])); o+=p+q+f'swap({e}, {f}); '
            elif k==9 and s.prev: t=s.nm(); o+=f'let {t} = {s.r.choice(s.prev)}(a, b, d, v, {s.at(vs)}, {s.at(vs)}); '; vs.append(t)
            elif k==10 and d: o+=f'if ({s.cond(vs)}) {{ {s.block(vs,d-1)[0]}return {s.ret(vs)}; }} else {{ {s.block(vs,d-1)[0]}unit }}; '
            elif d:
                t=s.nm(); x,xs=s.block(vs,d-1); y,ys=s.block(vs,d-1)
                o+=f'let {t} = if ({s.cond(vs)}) {{ {x}{s.at(xs)} }} else {{ {y}{s.at(ys)} }}; '; vs.append(t)
        return o,vs
def program(seed):
    r=random.Random(seed); fs=[]; names=[]
    for i in range(r.choice((1,1,2,3))):
        g=G(r,names); b,vs=g.block([],2); fs.append(f'fn f{i}({SIG}) -> usize {{ {WIDE}{b}{g.at(vs)} }}\n'); names.append(f'f{i}')
    return D+''.join(fs),names,r
LEAF={'a':['p.i','p.j','k'],'b':['i','j']}
def run(k,t,*a):
    with tempfile.NamedTemporaryFile('w',suffix='.nl',dir='/tmp') as h: h.write(t); h.flush(); return subprocess.run([k,*a,h.name],capture_output=True,text=True)
def one(a):
    k,seed,strong=a; t,names,r=program(seed); q=run(k,t+'fn main() -> unit { unit }\n','--audit-summaries')
    if q.returncode: return seed,'断る' if q.returncode==3 else 'audit '+str(q.returncode),q.stderr[:200]
    S={x['function']:x for x in map(json.loads,q.stdout.splitlines()) if 'collected' in x}; f=names[-1]; s=S[f]
    if s['unused']: return seed,'要約なし',s['unused']
    E=[(e['parameter'],'' if e['place']=='.' else e['place']) for e in s['effects']]
    hit=lambda p,x:any(q==p and (x==w or not w or x.startswith((w+'.',w+'[',w+'?')) or w.startswith((x+'?',))) for q,w in E)
    body='';bad=0;chk=0
    for _ in range(4):
        n,m=r.randrange(7),r.randrange(7); q0=[r.randrange(8) for _ in range(8)]; vb=r.random()<.5
        if r.random()<.3: q0[r.randrange(8)]=n
        A=[]
        for i,x in enumerate(LEAF['a']):
            if not hit('a',x): A.append((['q'+('@'+x.replace('.','@')),q0[i]]))
        for i,x in enumerate(LEAF['b']):
            if not hit('b',x): A.append(['o@'+x,q0[3+i]])
        if strong and not A: A=[]
        R=[]
        for z in s['relations']:
            if z['place']!='.': continue
            if z.get('from',0): R.append(f'usize({z["from"]}) <= r')
            if z.get('to',2**64-1)<2**64-1: R.append(f'r <= usize({z["to"]})')
            N={'n':n,'m':m}
            if 'entry_value_of' in z: R.append(f'r == usize({N[z["entry_value_of"]]})')
            R+=[f'r <= usize({N[x]})' for x in z.get('at_most',[])]+[f'usize({N[x]}) <= r' for x in z.get('at_least',[])]
        if strong: R.append(f'r <= usize({n})')
        chk+=len(A)+len(R)+2
        arr=[r.randrange(8) for _ in range(3)]
        after=''.join(f'let c{i} = {x.replace("@","@")}; assert(c{i} == usize({v})); ' for i,(x,v) in enumerate(A) if '@p@' not in x)
        if any('@p@' in x for x,_ in A): after+='let qp = q@p; '+''.join(f'let e{i} = qp@{x[-1]}; assert(e{i} == usize({v})); ' for i,(x,v) in enumerate(A) if '@p@' in x)
        if not hit('d','[]'): after+=''.join(f'let y{i} = loan_read(w) {{ |z| read(element(array_span(z), usize({i}))) }}; assert(y{i} == usize({v})); ' for i,v in enumerate(arr))
        whole=any(q=='v' and not w for q,w in E); pay=any(q=='v' for q,_ in E)
        if not whole: after+=f'let g = match e {{ A(x) => {{ '+('usize(100)' if pay else 'x')+' }, B => { usize(200) }, }; assert(g == usize('+(str(200) if vb else '100' if pay else str(q0[5]))+')); '
        body+=(f'{{ let q = Q {{ p: P {{ i: usize({q0[0]}), j: usize({q0[1]}) }}, k: usize({q0[2]}) }}; let o = P {{ i: usize({q0[3]}), j: usize({q0[4]}) }}; '
          f'let w = Array<usize,3>{{usize({arr[0]}), usize({arr[1]}), usize({arr[2]})}}; let e = {"V::B" if vb else f"V::A(usize({q0[5]}))"}; '
          f'let r = loan_write(q) {{ |a| loan_write(o) {{ |b| loan_write(w) {{ |d| loan_write(e) {{ |v| {f}(a, b, array_span(d), v, usize({n}), usize({m})) }} }} }} }}; '
          +''.join(f'assert({x}); ' for x in R)+after+'unit };\n')
    t2=t+'fn main() -> unit {\n'+body+'unit }\n'; q=run(k,t2)
    if q.returncode: return seed,'主を断る',q.stderr[:300]
    with tempfile.TemporaryDirectory(dir='/tmp') as d:
        open(d+'/a.c','w').write(q.stdout); g=subprocess.run(['gcc-14','-w','-std=c17','-O0','-fsanitize=undefined',d+'/a.c','-o',d+'/a'],capture_output=True,text=True)
        if g.returncode: return seed,'gcc',g.stderr[:200]
        z=subprocess.run([d+'/a'],capture_output=True,text=True,timeout=20)
    if z.returncode or z.stderr: open(f'/tmp/w/sf/{seed}.nl','w').write(t2)
    return seed,'合う' if not z.returncode and not z.stderr else '!!! 要約が違う',f'{chk}'
if __name__=='__main__':
    k,n=sys.argv[1],int(sys.argv[2]); s0=int(sys.argv[3]) if len(sys.argv)>3 else 1; st='--strong' in sys.argv; c=collections.Counter(); why=collections.Counter(); tot=0
    with ProcessPoolExecutor(4) as ex:
        for seed,x,y in ex.map(one,[(k,s0*100000+i,st) for i in range(n)],chunksize=8):
            c[x]+=1
            if x=='合う': tot+=int(y)
            else:
                why[(x,y[y.find('['):][:70])]+=1
                if x.startswith('!!!') and c[x]<4 and not st: print(x,seed)
    print(dict(c),'確かめた約束',tot); [print('  ',a,b) for a,b in why.most_common(5) if not st]
