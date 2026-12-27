"""DIR holds errors.py (the errors) and base/ (right programs with their references).
errs.py build DIR : makes DIR/programs, the programs with several errors and their keys.
errs.py single COMPILER DIR : the answers of a compiler to each error alone.
errs.py rounds COMPILER DIR : how often one compiles when after each run only the places are
repaired that the diagnostics name.
A diagnostic belongs to an error if a place in it (the main one or a note) is the line of the
key, a line of the repair, or a line in "also"."""
import sys,json,re,subprocess,pathlib,runpy,tempfile
def line(t,i): return t.count('\n',0,i)+1
def apply(base,errs,on):
    """The text with the errors in on, and for each the lines it covers."""
    spans=[]
    for k in on:
        o=errs[k][1]; assert base.count(o)==1,(k,base.count(o),o); spans.append((base.index(o),len(o),k))
    spans.sort(); out='';at=0;cover={}
    for i,n,k in spans:
        assert i>=at,('overlap',k); out+=base[at:i]; a=len(out); out+=errs[k][2]; cover[k]=(a,len(out)); at=i+n
    return out+base[at:],cover
def key(text,errs,cover,on):
    r=[]
    for k in on:
        e=errs[k]; a,b=cover[k]; m=e[3]; hits=[i.start() for i in re.finditer(re.escape(m),text)]
        assert hits,(k,m)
        # the place is the hit in the wrong text itself, else the first behind it, else the only one
        inside=[h for h in hits if h<=b and h+len(m)>=a]; behind=[h for h in hits if h>=a]
        h=(inside or behind or hits)[0]
        also=[]
        for x in(e[5] if len(e)>5 else []):
            q=[line(text,i.start()) for i in re.finditer(re.escape(x),text)]; assert q,(k,x); also+=q
        r.append(dict(id=k+1,kind=e[0],line=line(text,h),why=e[4],wrong=e[2],right=e[1],repair=[line(text,a),line(text,b)],also=sorted(set(also))))
    return r
def build(which):
    P=runpy.run_path(f'{which}/errors.py')['P']; d=pathlib.Path(which)/'programs'; d.mkdir(parents=True,exist_ok=True)
    for f in d.glob('*'): f.unlink()
    for name,b,errs in P:
        base=open(f'{which}/base/{b}.nl').read(); on=list(range(len(errs))); t,c=apply(base,errs,on)
        (d/f'{name}.nl').write_text(t); (d/f'{name}.right.nl').write_text(base); (d/f'{name}.json').write_text(json.dumps(dict(base=b,errors=key(t,errs,c,on)),indent=1)+'\n')
    print(which,len(P),'programs',sum(len(e) for *_,e in P),'errors')
def ask(comp,text):
    with tempfile.NamedTemporaryFile('w',suffix='.nl') as f:
        f.write(text); f.flush(); r=subprocess.run([*comp,'--check',f.name],capture_output=True,text=True,timeout=120)
    ds=[]
    for l in (r.stdout+r.stderr).splitlines():
        m=re.match(r'.*?\.nl:(\d+):\d+-(\d+):\d+: (\w+)(?:\([^)]*\))?(?:\[([^\]]*)\])?: (.*)',l)
        if m:
            if m[3]=='note' and ds: ds[-1]['lines'].append(int(m[1]))
            elif m[3]!='note': ds.append(dict(lines=[int(m[1])],code=m[4],msg=m[5]))
    return r.returncode,ds
def owns(d,k,notes=False):
    """Does the main place (or a note) lie on a line of this error? A block that is not
    closed as it should be may be named at its next line."""
    return any(l==k['line'] or k['repair'][0]<=l<=k['repair'][1] or l in k['also'] or (k['kind'] in('form','owner') and l==k['line']+1)
        for l in(d['lines'] if notes else d['lines'][:1]))
def found(ds,keys):
    """The errors that the diagnostics name, and the diagnostics that name none."""
    hit=set();stray=[]
    for d in ds:
        h=[k['id'] for k in keys if owns(d,k)] or [k['id'] for k in keys if owns(d,k,True)]
        # one diagnostic can not stand for two errors: the nearest place counts
        if h: hit.add(min(h,key=lambda i:(i in hit,min(abs(k['line']-l) for k in keys if k['id']==i for l in d['lines']))))
        else: stray.append(d)
    return hit,stray
if __name__=='__main__':
    if sys.argv[1]=='build': build(sys.argv[2]); sys.exit()
    comp,d=sys.argv[2:4]; comp=comp.split(); P={n:(b,e) for n,b,e in runpy.run_path(f'{d}/errors.py')['P']}
    tot=[]
    for name in P:
        b,errs=P[name]; base=open(f'{d}/base/{b}.nl').read()
        if sys.argv[1]=='single':
            for k in range(len(errs)):
                t,c=apply(base,errs,[k]); q=key(t,errs,c,[k])[0]; r,ds=ask(comp,t)
                print(name,k+1,q['kind'],'key',q['line'],'->',r,[(x['lines'],x['code'],x['msg'][:70]) for x in ds],'' if ds and found(ds,[q])[0] else '   <<<<')
        else:
            on=list(range(len(errs))); n=0; bad=[]
            while True:
                t,c=apply(base,errs,on); r,ds=ask(comp,t); n+=1
                if r==0: break
                q=key(t,errs,c,on); hit,stray=found(ds,q); bad+=[(x['lines'],x['code'],x['msg'][:60]) for x in stray]
                if n==1: first=len(hit); shown=len(ds)
                if not on: print(name,'the right program is refused',ds); break
                # nothing is named: a person would look for the first one that is left
                on=[k for k in on if k+1 not in hit] if hit else on[1:]
            tot.append((len(errs),first,shown,len(bad),n))
            print(f'{name}: {len(errs)} errors; the first run gives {shown} diagnostics and names {first}; accepted in run {n}{" with errors left "+str([k+1 for k in on]) if on else ""}',bad or '')
    if tot:
        e,f,sh,b,n=map(sum,zip(*tot)); print(f'{len(tot)} programs, {e} errors, named in the first run {f} by {sh} diagnostics; diagnostics that name none: {b}; accepted within 5 runs: {sum(x[-1]<=5 for x in tot)}, within 3: {sum(x[-1]<=3 for x in tot)}')
