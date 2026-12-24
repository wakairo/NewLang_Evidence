"""First-stop cause by intervention: change ONE earlier construct and see whether the same stop disappears.
usage: cause.py STATE(base|proto) RESULTS OUT"""
import sys,os,re,csv,json,collections,subprocess,tempfile,copy
from concurrent.futures import ThreadPoolExecutor
import fuzz56 as F
W='/home/user/w'; N=W+'/proto2/build/newlangc'
state,res,out=sys.argv[1:4]
ENV=dict(os.environ); ENV.update({'NO_FIELD':'1','NO_PTR':'1'} if state=='base' else {})
def chk(src):
    with tempfile.NamedTemporaryFile('w',suffix='.nl',dir='/dev/shm') as f:
        f.write(src); f.flush(); r=subprocess.run([N,'--check',f.name],capture_output=True,text=True,env=ENV)
    if r.returncode==0: return None,'ok'
    d=re.search(r'error\((\w+)\)\[([^\]]+)\]',r.stderr); p=re.search(r':(\d+):(\d+)',r.stderr)
    l=src.split('\n')[int(p[1])-1]; k=re.findall(r'\blet ([a-z]\d+_?) = ',l[:int(p[2])])
    return (k[-1] if k else l[:30]),d[2]
def walk(b,path=()):
    for i,s in enumerate(b):
        yield path+(i,),s
        if s[0]=='if': yield from walk(s[2],path+(i,2)); yield from walk(s[3],path+(i,3))
        elif s[0]=='alloc': yield from walk(s[2],path+(i,2))
def edit(b,path,f):
    b=list(b)
    if len(path)==1: b[path[0]:path[0]+1]=f(b[path[0]]); return b
    i,k=path[0],path[1]; s=list(b[i]); s[k]=edit(s[k],path[2:],f); b[i]=tuple(s); return b
def writes(b): return any(s[0]=='link' for _,s in walk(b))
def full(b):
    outs=[[]]
    for s in b:
        if s[0]=='if': alts=full(s[2])+full(s[3])
        elif s[0]=='alloc': alts=[[]]+[[('alloc',s[1],r)] for r in full(s[2])]
        elif s[0] in('selp','sell'): alts=[[(s[0],s[1],s[2],s[a],s[a])] for a in(3,4)]
        else: alts=[[s]]
        outs=[o+a for o in outs for a in alts][:64]
    return outs
def all_joins(prog,dom,key):
    for x in full(prog):
        x=[s for s in x]
        try: k,_=chk(F.emit(x,dom,{}))
        except KeyError: return False
        if k==key: return False
    return True
def one(seed):
    prog,dom=F.make(int(seed)); 
    try: base=F.emit(prog,dom,{})
    except KeyError: return seed,'emit','',[]
    key,diag=chk(base)
    if key is None: return seed,'moves without asserts','',[]
    site=[(p,s) for p,s in walk(prog) if len(s)>1 and s[1]==key]
    if not site: return seed,'?'+key,diag,[]
    sp,ss=site[0]
    if ss[0]=='selp':
        k,_=chk(F.emit(edit(prog,sp,lambda s:[('selp',s[1],s[2],s[3],s[3])]),dom,{}))
        same=dom[ss[3]]==dom[ss[4]]
        return seed,'ptr choice, '+('one Domain' if same else 'two Domains'),diag,['confirmed' if k!=key else 'NOT']
    causes=[]; order=[p for p,_ in walk(prog)]
    for p,s in walk(prog):
        if order.index(p)>=order.index(sp): break
        if s[0]=='if':
            if sp[:len(p)]==p: continue          # the stop is inside this arm, no join yet
            v=[edit(prog,p,lambda s,a=a:list(s[a])) for a in(2,3)]; w='field' if writes(s[2])or writes(s[3]) else 'other'
            kind='IF arms write a link' if w=='field' else 'IF arms, no link write'
        elif s[0]=='sell': v=[edit(prog,p,lambda s,a=a:[('sell',s[1],s[2],s[a],s[a])]) for a in(3,4)]; kind='link choice'
        elif s[0]=='selp': v=[edit(prog,p,lambda s,a=a:[('selp',s[1],s[2],s[a],s[a])]) for a in(3,4)]; kind='ptr choice'
        elif s[0]=='alloc' and sp[:len(p)]!=p: v=[edit(prog,p,lambda s:[])]; kind='allocation MATCH'+(' writes a link' if writes(s[2]) else '')
        else: continue
        ok=True
        for q in v:
            try: k,_=chk(F.emit(q,dom,{}))
            except KeyError: ok=False; break
            if k==key: ok=False; break
        if ok: causes.append((kind,'x'))
    if not causes:                                   # nested joins: resolve one construct with everything inside it
        for p,s in walk(prog):
            if len(p)>1 or order.index(p)>=order.index(sp) or sp[:len(p)]==p or s[0] not in('if','alloc'): continue
            q=[edit(prog,p,lambda s,r=r:r) for r in full([s])][:32]; ok=True
            for x in q:
                try: k,_=chk(F.emit(x,dom,{}))
                except KeyError: ok=False; break
                if k==key: ok=False; break
            if ok: causes.append(('nested joins in one IF' if s[0]=='if' else 'nested joins in one allocation','x'))
    if not causes: causes=[('several separate joins','x')] if all_joins(prog,dom,key) else []
    return seed,'followed link unknown',diag,[c[0] for c in causes]
if __name__=='__main__':
    S=[r['seed'] for r in csv.DictReader(open(res),delimiter='\t') if r['outcome'] in('check-stop','bad-other')]
    exp={r['seed']:r['outcome'] for r in csv.DictReader(open(res),delimiter='\t')}
    with ThreadPoolExecutor(4) as ex: R=list(ex.map(one,S))
    json.dump([(*r,exp[r[0]]) for r in R],open(out,'w'))
    for o in('check-stop','bad-other'):
        print(o); C=collections.Counter((r[1],r[2],' + '.join(sorted(set(r[3])))) for r in R if exp[r[0]]==o)
        for k,v in C.most_common(20): print('  ',v,k)
