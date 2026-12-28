"""notboth.py: "not both A and B" and then "A holds", so "B does not" (#2590, cycle 20).
  notboth.py COMPILER SEED COUNT [--base COMPILER] [--jobs N] [--keep DIR]
Each case is a good program and one that is wrong by one change. The first test is written in many ways (&&, ||, !, else, return, a kept
`bool`, three parts); the second makes one part known; the use needs the other. The wrong ones:
 other    the wrong part is made known                    weak     the first test is a little too weak, or says "not either" the wrong way round
 changed  a field that a test read is written in between (also in a function that is called)     use      another index or operand is used
Truth: runs by the interpreter (bools.py), over all small and some extreme arguments."""
import sys,random,pathlib,tempfile,collections
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent)); import bools
ind=bools.ind; NO={'<':'>=','<=':'>','>':'<=','>=':'<','==':'!=','!=':'=='}; TURN={'<':'>','<=':'>=','>':'<','>=':'<=','==':'==','!=':'!='}
class Atom:
    def __init__(s,a,op,b): s.a,s.op,s.b=a,op,b
    def no(s): return Atom(s.a,NO[s.op],s.b)
    def text(s,r): return f'{s.a} {s.op} {s.b}' if r.random()<.7 else f'{s.b} {TURN[s.op]} {s.a}'
def first(r,P,out,named):
    """leaves the function where all of P hold: text"""
    q=r.random(); o=r.sample(P,len(P)); a=' && '.join(p.text(r) for p in o); n=' || '.join(p.no().text(r) for p in o)
    if named:
        k=[f'k{i}' for i in range(len(o))]; L=''.join(f'let {x} = {p.text(r)};\n' for x,p in zip(k,o)); c=' && '.join(k)
        if q<.4: return L+f'if ({c}) {{ return {out}; }} else {{ unit }};\n',None
        if q<.7: return L+f'let both = {c};\nif (both) {{ return {out}; }} else {{ unit }};\n',None
        return L+f'let some = {" || ".join("!"+x for x in k)};\nif (!some) {{ return {out}; }} else {{ unit }};\n',None
    if q<.35: return f'if ({a}) {{ return {out}; }} else {{ unit }};\n',None
    if q<.5: return f'if ({n}) {{ unit }} else {{ return {out}; }};\n',None
    if q<.65: return f'if (!{{ {n} }}) {{ return {out}; }} else {{ unit }};\n',None
    if q<.85: return f'if ({a}) {{ {out} }} else {{\n','\n}'
    return f'if ({n}) {{\n',f'\n}} else {{ {out} }}'
def second(r,K,use,out,deep):
    """K hold here, then the use"""
    k=' && '.join(p.text(r) for p in K); n=' || '.join(p.no().text(r) for p in K); q=r.random()
    if q<.45 or deep: return f'if ({k}) {{\n{ind(use)}\n}} else {{ {out} }}'
    if q<.8: return f'if ({n}) {{ return {out}; }} else {{ unit }};\n{use}'
    return f'if ({n}) {{ {out} }} else {{\n{ind(use)}\n}}'
def case(r):
    """parameters, result, value to leave with, helpers; good (P, K, use, between), bad {kind: the same}"""
    k=r.choice(['index','index','divide','divide','field','three','merge','sub','bool']); rd='span<read,u8>'
    if k=='index':
        A,B=Atom('i','>=','len(s)'),Atom('j','>=','len(t)'); u,v='read(element(t, j))','read(element(s, i))'; x=r.random()<.5; K,U,V=([A],u,v) if x else ([B],v,u)
        return k,[('s',rd),('t',rd),('i','usize'),('j','usize')],'u8','u8(0)','',([A,B],K,U,''),{'other':([A,B],[K[0].no()],U,''),'use':([A,B],K,U.replace(*(('j)','i)') if x else ('i)','j)'))),''),'weak':([Atom('i','>=','len(s)'),Atom('j','>','len(t)')] if x else [Atom('i','>','len(s)'),B],K,U,'')}
    if k=='divide':
        T=r.choice(['i8','i32','i64']); lo=bools.RG[T][0]; z=lambda v:f'{T}({v})'; A,B=Atom('a','==',z(lo)),Atom('b','==',z(-1)); Z=Atom('b','!=',z(0)); K=[Z]+r.choice([[],[],[B]])
        return k,[('a',T),('b',T)],T,z(r.choice([0,1,lo])),'',([A,B],K,'a / b',''),{'weak':([Atom('a','==',z(lo+1)),B],K,'a / b',''),'use':([A,B],K,'b / a',''),'other':([A,Atom('b','==',z(1))],K,'a / b','')}
    if k=='field':
        A,B=Atom('read(p@at)','>=','len(s)'),Atom('read(p@end)','>=','len(s)'); u='read(element(s, read(p@end)))'
        g=r.choice(['','store(p@seen, k);\n']); b=r.choice(['store(p@end, k);\n','move_all(p, k);\n'])
        return k,[('s',rd),('p','ref<write,Pos>'),('k','usize')],'u8','u8(0)','struct Pos { at: usize, end: usize, seen: usize }\nfn move_all(p: ref<write,Pos>, k: usize) -> unit { store(p@seen, k); store(p@end, k); }\n',([A,B],[A],u,g),{'changed':([A,B],[A],u,b),'other':([A,B],[A.no()],u,g)}
    if k=='three':
        A,B,D=Atom('i','>=','len(s)'),Atom('j','>=','len(s)'),Atom('n','>=','len(s)'); u='read(element(s, n))'
        return k,[('s',rd),('i','usize'),('j','usize'),('n','usize')],'u8','u8(0)','',([A,B,D],[A,B],u,''),{'other':([A,B,D],[A],u,''),'weak':([A,B,D],[A,B.no()],u,'')}
    if k=='merge':
        A,B=Atom('i','==','len(s)'),Atom('j','==','len(t)'); X=[Atom('i','<=','len(s)'),Atom('j','<=','len(t)')]
        return k,[('s',rd),('t',rd),('i','usize'),('j','usize')],'u8','u8(0)','',([A,B],X+[A],'read(element(t, j))',''),{'other':([A,B],X+[A.no()],'read(element(t, j))',''),'weak':([A,B],[X[0],A],'read(element(t, j))','')}
    if k=='sub':
        A,B=Atom('x','<','y'),Atom('z','<','y'); 
        return k,[('x','usize'),('y','usize'),('z','usize')],'usize','usize(0)','',([A,B],[A],'z - y',''),{'other':([A,B],[A.no()],'z - y',''),'use':([A,B],[A],'x - y','')}
    A,B=Atom('i','>=','len(s)'),Atom('m','!=','u8(0)')
    return k,[('s',rd),('i','usize'),('m','u8')],'u8','u8(0)','',([A,B],[B],'read(element(s, i))',''),{'other':([A,B],[B.no()],'read(element(s, i))',''),'weak':([Atom('i','>','len(s)'),B],[B],'read(element(s, i))','')}
def build(r,q,T,out,H,x):
    P,K,use,mid=x; named=r.random()<.3; a,b=first(r,P,out,named); d=b is not None; body=mid+second(r,K,use,out,d)
    if d: body=a+ind(body)+b
    else: body=a+body
    return H+f'fn f({", ".join(f"{n}: {t}" for n,t in q)}) -> {T} {{\n{ind(body)}\n}}\n'
def make(seed):
    r=random.Random(seed); k,q,T,out,H,g,bad=case(r); w=r.choice(list(bad)); s=r.random(); return k,w,build(random.Random(s),q,T,out,H,g),build(random.Random(s),q,T,out,H,bad[w])
def one(j):
    seed,i,cs,keep=j; k,w,g,b=make(seed*1000003+i); o=[]
    with tempfile.TemporaryDirectory() as d:
        for n,t in(('good',g),(w,b)): p=pathlib.Path(keep or d)/f'{seed}-{i}-{n}.nl'; p.write_text(t); o.append((f'{i}-{n}',k,n,*bools.truth(t),[bools.ck(c,p) for c in cs]))
    return o
def main():
    A=sys.argv[1:]; opt=lambda n,d=None: (A.pop(A.index(n)+1),A.remove(n))[0] if n in A else d
    base=opt('--base'); jobs=int(opt('--jobs',4)); keep=opt('--keep'); cs=[A[0]]+([base] if base else [])
    if keep: pathlib.Path(keep).mkdir(parents=True,exist_ok=True)
    with ProcessPoolExecutor(jobs) as ex: R=[x for o in ex.map(one,[(int(A[1]),i,cs,keep) for i in range(int(A[2]))],chunksize=8) for x in o]
    wrong=[x[:5] for x in R if x[2]=='good' and x[3]!='fine']; print('good ones with a broken run:',len(wrong),wrong[:4])
    print(f'{"case":8}{"good":>6}{"passed":>8}'+(f'{"base":>7}' if base else '')+f'{"broken":>8}{"passed (FALSE)":>16}{"bad by plan, no broken run":>28}')
    for k in sorted({x[1] for x in R}):
        X=[x for x in R if x[1]==k]; g=[x for x in X if x[2]=='good' and x[3]=='fine']; b=[x for x in X if x[3]!='fine']; n=[x for x in X if x[2]!='good' and x[3]=='fine']; a=lambda S,z=0: sum(x[5][z][0]=='ok' for x in S)
        print(f'{k:8}{len(g):6}{a(g):8}'+(f'{a(g,1):7}' if base else '')+f'{len(b):8}{a(b):16}{len(n):28}')
    print('FALSE',[x[0] for x in R if x[3]!='fine' and x[5][0][0]=='ok']); print('codes of refused good:',collections.Counter((x[1],x[5][0][0]) for x in R if x[2]=='good' and x[5][0][0]!='ok').most_common(9))
    if base: print('LOST',[x[0] for x in R if x[5][1][0]=='ok'!=x[5][0][0]])
    print('slowest s',max((round(x[5][0][1],2),x[0]) for x in R),'crash',[x[0] for x in R if any('crash' in y[0] for y in x[5])])
if __name__=='__main__': main()
