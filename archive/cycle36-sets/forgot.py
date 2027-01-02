#!/usr/bin/env python3
"""forgot.py REPO BASE NEW [PER_SET] -- the effect log with one note taken out at a time (the sites are found as P's forgotten_each.py finds them), BASE and NEW side by side, on the wrong programs of Track T's sets (#2703).
NEW has to refuse every wrong program whatever note is missing. REPO is a clone of the compiler that holds both commits."""
import collections,itertools,os,random,re,shutil,subprocess,sys,tempfile
from concurrent.futures import ThreadPoolExecutor
REPO,N=sys.argv[1],int(sys.argv[4]) if len(sys.argv)>4 else 400; REV={'base':sys.argv[2],'new':sys.argv[3]}; sys.argv=['x']
import cross,leaves,stale,overlap
def wrong():
    r=random.Random(36); W=collections.OrderedDict()
    W['leaves']=[t for n,t,v in leaves.programs() if n[-1]=='wrong']; W['stale']=[t for n,t,v in stale.programs() if not v]
    W['overlap']=[t for n,t,v in itertools.chain(overlap.part1(),overlap.part3(),overlap.pairs(5,4000)) if None in v]
    for k,s in(('cross',cross.STYLES),('cross in a loop',cross.LOOPS),('cross wrapped',cross.WRAPPED)): W[k]=[p for n,p,v in cross.programs(29,7,s) if v!=[2,2]]
    return [(k,t if isinstance(t,str) else cross.source(t)) for k,L in W.items() for t in r.sample(L,min(N,len(L)))]
D='-DNL_REUSE_ANSWERS=1 -DNL_SUMMARY_ENTRIES=ENTRIES_NEEDED -DNL_SUMMARY_RETURN=RETURN_NEEDED'.split()
def sh(*a): subprocess.run(a,check=True)
def sites(d):
    S=[]
    for f in('semantic_check.c','told_call_internal.h','function_summary_internal.h'):
        t=open(f'{d}/src/{f}').read()
        for m in re.finditer(r'\b(note_effect|effect_note_path)\(',t):
            if 'static' not in t[t.rfind('\n',0,m.start()):m.start()]: S.append((f,m.start(),t[:m.start()].count('\n')+1))
    return S
def build(x):
    w,v,i,s=x; d=f'{w}/{v}'; e=f'{w}/{v}-{i}'; shutil.copytree(d+'/src',e)
    if s:
        t=open(f'{e}/{s[0]}').read(); open(f'{e}/{s[0]}','w').write(t[:s[1]]+'X'+t[s[1]:])
        h=open(e+'/semantic_check.c').read(); open(e+'/semantic_check.c','w').write('#define Xnote_effect(...) ((void)0)\n#define Xeffect_note_path(...) ((void)0)\n'+h)
    sh('gcc','-O1','-w','-std=c17','-D_GNU_SOURCE',*D,'-I'+e,'-I'+d+'/include','-c',e+'/semantic_check.c','-o',e+'.o'); shutil.rmtree(e)
    sh('gcc','-o',e,e+'.o',*[f'{d}/o/{o}' for o in os.listdir(d+'/o')],'-lm'); return e
if __name__=='__main__':
    P=wrong(); print('wrong programs',len(P),dict(collections.Counter(k for k,_ in P)))
    with tempfile.TemporaryDirectory() as w, ThreadPoolExecutor(4) as E:
        S={}
        for v,c in REV.items():
            os.makedirs(f'{w}/{v}'); subprocess.run(f'git -C {REPO} archive {c} src include | tar x -C {w}/{v}',shell=True,check=True); S[v]=[None]+sites(f'{w}/{v}'); os.makedirs(f'{w}/{v}/o')
            list(E.map(lambda c:sh('gcc','-O1','-w','-std=c17','-D_GNU_SOURCE',*D,f'-I{w}/{v}/src',f'-I{w}/{v}/include','-c',f'{w}/{v}/src/{c}','-o',f'{w}/{v}/o/{c}.o'),[c for c in os.listdir(f'{w}/{v}/src') if c.endswith('.c') and c!='semantic_check.c']))
        assert len(S['base'])==len(S['new']); X=dict(zip([(v,i) for v in S for i in range(len(S[v]))],E.map(build,[(w,v,i,s) for v in S for i,s in enumerate(S[v])])))
        for j,(k,t) in enumerate(P): open(f'{w}/{j}.nl','w').write(t)
        T=collections.Counter()
        for i,s in enumerate(S['base']):
            o=[]
            for v in S:
                a=[P[j][0] for j,ok in enumerate(E.map(lambda j:subprocess.run([X[v,i],'--check',f'{w}/{j}.nl'],capture_output=True).returncode==0,range(len(P)))) if ok]; T[v]+=len(a); o.append(f'{v} accepts {len(a)} {dict(collections.Counter(a)) if a else ""}')
            print('nothing out' if not s else f'{s[0]}:{s[2]}','|',' | '.join(o),flush=True)
        print('wrong accepted in all',dict(T))
