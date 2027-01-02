"""終える権利 exclusive ref<read,LifetimeDomain> を受け取る関数（#2557、第35回）の乱数。同じ処理を、関数に分けた形と、呼出しを中身に置き換えた形の2つで出す。
関数は、権利を下の関数へ渡す、腕の中で終える、終える前後に呼ぶ、別の名前へ移す、持ち主と ptr を別々に受ける、空いた枠に作り直す（別の貸出し）、根を1つ残す、を混ぜる。
わざとする誤り：2度終える、別の Domain、終えた ptr を後で読む、終え忘れ、確保の入れ違え、権利を移した後に使う。
usage: ending35.py 種 本数 newlangc   関数の形と置き換えた形の、合否・理由・動かした答えを比べる。"""
import sys,random,os,re,tempfile,collections
TY='struct N { v: u8, k: u8 }\nstruct B { y: ptr<N>, a: Allocation }\n'; EX='exclusive ref<read,LifetimeDomain>'
class G:
    def __init__(s,seed): s.r=random.Random(seed); s.n=0; s.F=[]; s.risk=s.r.choice([0,0,0,.08,.2])
    def k(s): s.n+=1; return s.n
    # 式の並び。E は {名前:種類}（'B' か ('p',y,a)）。返り値は (文の列)。呼出しは ('call',関数番号,実引数)
    def body(s,E,z,lv,cond):
        r=s.r; out=[]; E=dict(E); order=list(E); r.shuffle(order)
        for o in order:
            if r.random()<s.risk*.5: continue   # 終え忘れ
            n=s.k(); a=r.random(); tw=r.random()<s.risk*.5
            if a<.35 or lv==0: out.append(s.end(o,E[o],z,n))
            elif a<.55: out.append(f'if ({r.choice(cond)}) {{ {s.one(o,E[o],z,lv-1,cond)}unit }} else {{ {s.one(o,E[o],z,lv-1,cond)}unit }}; ')
            elif a<.65: w=f'w{n}'; out.append(f'let uu{n} = {{ let {w} = {z}; {s.one(o,E[o],w,lv-1,cond)}unit }}; ')
            else: out.append(s.one(o,E[o],z,lv-1,cond))
            if tw: out.append(s.end(o,E[o],z,s.k()))
        return ''.join(out)
    def one(s,o,K,z,lv,cond): return s.fcall({o:K},z,lv,cond) if s.r.random()<.8 else s.end(o,K,z,s.k())
    def end(s,o,K,z,n):
        if K=='B': return f'let B {{ y: y{n}, a: a{n} }} = {o}; let e{n} = destroy(y{n}, {z}); let b{n} = erase_slot<N>(e{n}); deallocate(a{n}, b{n}); '
        return f'let e{n} = destroy({K[1]}, {z}); let b{n} = erase_slot<N>(e{n}); deallocate({K[2]}, b{n}); '
    def fcall(s,E,z,lv,cond):
        """E を終える関数を新しく作り、呼ぶ"""
        n=s.k(); ps=[]; ar=[]; I={}
        for j,(o,K) in enumerate(E.items()):
            if K=='B' and s.r.random()<.5: ps.append((f'p{n}_{j}','B')); ar.append(o); I[f'p{n}_{j}']='B'
            elif K=='B': ps.append((f'p{n}_{j}','B')); ar.append(o); I[f'p{n}_{j}']='B'
            else:
                ps+= [(f'q{n}_{j}','ptr<N>'),(f'm{n}_{j}','Allocation')]; ar+=[K[1],K[2]]; I[f'i{n}_{j}']=('p',f'q{n}_{j}',f'm{n}_{j}')
        zz=f'z{n}'; pos=s.r.randrange(len(ps)+1); ps.insert(pos,(zz,EX)); ar.insert(pos,z); ps.append((f'c{n}','bool')); ar.append(s.r.choice(cond))
        b=s.body(I,zz,lv,[f'c{n}']); s.F.append((f'f{n}',ps,b)); return f'@f{n}({", ".join(ar)})@; '
def expand(t,F,inl):
    def sub(m):
        nm,args=m[1],[x.strip() for x in m[2].split(',')]
        if not inl: return f'{nm}({", ".join(args)})'
        ps,b=F[nm]; b=expand(b,F,True); s=''
        for x in re.findall(r'let (w\d+) = \w+; ',b): y=re.search(r'let '+x+r' = (\w+); ',b); b=re.sub(r'\b'+x+r'\b',y[1],b.replace(y[0],''))
        for (p,T),a in zip(ps,args):
            if T==EX or T=='bool' or T=='ptr<N>': b=re.sub(r'\b'+p+r'\b',a,b)
            else: s+=f'let {p} = {a}; '
        n=nm[1:]; return f'let r{n} = {{ {s}{b}unit }}'
    return re.sub(r'@(f\d+)\(([^@]*)\)@',sub,t)
def prog(seed):
    g=G(seed); r=g.r; N=['x','y','w'][:r.randint(1,3)]; dom={n:'d1' for n in N}
    if r.random()<g.risk*2: dom[r.choice(N)]='d2'
    elif r.random()<.25: dom[N[-1]]='d2'
    byd=dict(dom) if r.random()<.97-g.risk else {n:'d1' for n in N}
    t=''; E={}
    al={n:n+'o' for n in N}
    if len(N)>1 and r.random()<g.risk: al[N[0]],al[N[1]]=al[N[1]],al[N[0]]
    for n in N:
        if r.random()<.6: t+=f'let {n}b = B {{ y: {n}r, a: {al[n]} }}; '; E[n]=(f'{n}b','B')
        else: E[n]=(f'{n}i',('p',n+'r',al[n]))
    groups=[]
    for d in('d1','d2'):
        m=[n for n in N if byd[n]==d]
        if len(m)>1 and r.random()<.4: groups+=[(d,m[:1]),(d,m[1:])]
        elif m: groups.append((d,m))
    r.shuffle(groups); done=[]
    for d,m in groups:
        for q in N:
            if (q not in done or r.random()<g.risk) and r.random()<.5: k=g.k(); t+=f'let v{k} = loan_read({dom[q]}) {{ |s| let q = ref_from_ptr(read, {q}r, s); read(q@v) }}; '
        t+=f'let g{g.k()} = loan_exclusive_read({d}) {{ |z| {g.body({E[n][0]:E[n][1] for n in m},"z",r.randint(0,3),["c","d"])}unit }}; '; done+=m
    F={f:(p,b) for f,p,b in g.F}; out=[]
    H=''.join(f'match try_allocate_one<N>() {{ None => {{ {"".join(f"let e{x} = loan_exclusive_read({dom[x]}) {{ |z| destroy({x}r, z) }}; deallocate({x}o, erase_slot<N>(e{x})); " for x in N[:i])}finalize_domain(d1); finalize_domain(d2); u8(0) }}, Some(g{n}) => {{ let OneBacking {{ allocation: {n}o, raw: {n}w }} = g{n}; let {n}p = into_slot<N>({n}w); let {n}r = loan_read({dom[n]}) {{ |s| initialize({n}p, N {{ v: u8({i+1}), k: u8(9) }}, s) }}; ' for i,n in enumerate(N))
    for inl in(False,True):
        fs='' if inl else ''.join(f'fn {f}({", ".join(p+": "+T for p,T in ps)}) -> unit {{ {expand(b,F,False)}unit }}\n' for f,ps,b in g.F)
        out.append(TY+fs+f'export(c) fn go(c: bool, d: bool) -> u8 {{ let d1 = lifetime_domain(); let d2 = lifetime_domain(); {H}{expand(t,F,inl)}finalize_domain(d1); finalize_domain(d2); u8(7) {"}, } "*len(N)}}}\nfn main() -> unit {{ unit }}\n')
    return out
if __name__=='__main__':
    A=sys.argv[1:]; sys.argv=['x']; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import run
    if A[0].startswith('show:'): print('\n----\n'.join(prog(int(A[0][5:])))); sys.exit()
    from concurrent.futures import ThreadPoolExecutor
    def one(s): a,b=prog(s); return s,run.run(A[2],a),run.run(A[2],b),a.count('exclusive ref')
    C=collections.Counter(); bad=[]; df=collections.Counter(); lv=collections.Counter()
    with ThreadPoolExecutor(3) as ex:
        for s,a,b,n in ex.map(one,range(int(A[0]),int(A[0])+int(A[1]))):
            C[('関数 '+('受理' if a[0]==0 else '断る'),'置換え '+('受理' if b[0]==0 else '断る'))]+=1; lv[min(n,9)]+=1
            if a[3] not in('','動いた') or b[3] not in('','動いた') or (a[0]==0)!=(a[1]==0) or (b[0]==0)!=(b[1]==0) or (a[0]==0)!=(b[0]==0): bad.append((s,a,b))
            elif a[2]!=b[2]: df[a[2]+' / '+b[2]]+=1
            elif a[0]: lv['理由 '+a[2]]+=1
    print(dict(C)); print('関数の数と、断りの理由',dict(lv)); print('理由だけ違う',df.most_common(8)); print('疑い',len(bad)); [print('  ',x) for x in bad[:12]]
