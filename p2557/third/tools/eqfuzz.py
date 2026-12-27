"""eqfuzz.py NEWLANGC SEED N: loops that end at an equality, tried for every small input."""
import sys,random,subprocess,collections,os,concurrent.futures as cf
def prog(seed):
    r=random.Random(seed); lo=r.choice(['0','0','n','2']); end=r.choice(['n','m','5','n','0'])
    step=r.choice([1,1,1,1,2,-1,-1]); pre=r.choice([None,('n','m'),('m','n'),None])
    op=r.choice(['==','==','!=']); extra=r.choice([None,None,('>',r.choice(['n','m','7']))])
    use=r.choice(['elem','add','sub','none','elem']); two=r.random()<.3
    # with "two", a second counter goes the same way as the first
    return dict(lo=lo,end=end,step=step,pre=pre,op=op,extra=extra,use=use,two=two,order=r.random()<.5)
L=lambda x: x if x in('n','m','i') else 'usize(%s)'%x
def src(p):
    o=['fn f(s: span<read,u8>, m: usize) -> usize {','  let n = len(s);']
    if p['pre']: o.append('  if (%s > %s) { return usize(0); } else { unit };'%p['pre'])
    o.append('  loop (i = %s%s) {'%(L(p['lo']),', j = %s'%L(p['lo']) if p['two'] else ''))
    e='    if (i == %s) { break i; } else { unit };'%L(p['end']) if p['op']=='==' else '    if (i != %s) { unit } else { break i; };'%L(p['end'])
    x=['    if (i > %s) { break i; } else { unit };'%L(p['extra'][1])] if p['extra'] else []
    o+= x+[e] if p['order'] else [e]+x
    v='j' if p['two'] else 'i'
    if p['use']=='elem': o.append('    let x = read(element(s, %s));'%v)
    if p['use']=='add': o.append('    let x = %s + usize(1);'%v)
    if p['use']=='sub': o.append('    let x = %s - %s;'%(L(p['end']),v))
    st=lambda y:'%s %s usize(%d)'%(y,'+' if p['step']>0 else '-',abs(p['step']))
    o.append('    continue(%s%s);'%(st('i'),', '+st('j') if p['two'] else '')); o+=['  }','}']
    return '\n'.join(o)
M=2**64-1
def safe(p,n,m):
    E=dict(n=n,m=m); g=lambda x:E[x] if x in E else int(x)
    if p['pre'] and g(p['pre'][0])>g(p['pre'][1]): return True
    i=g(p['lo']); seen=0
    while True:
        if p['order'] and p['extra'] and i>g(p['extra'][1]): return True
        if i==g(p['end']): return True
        if p['extra'] and i>g(p['extra'][1]): return True
        if p['use']=='elem' and i>=n: return False
        if p['use']=='sub' and g(p['end'])<i: return False
        i+=p['step']
        if i<0 or i>M: return False
        seen+=1
        if seen>400: return False  # never meets the end: wraps
def work(a):
    e,s=a; p=prog(s); good=all(safe(p,n,m) for n in range(12) for m in range(12))
    q=subprocess.run([e,'--check','/dev/stdin'],input=src(p)+'\n',capture_output=True,text=True)
    return s,good,q.returncode,(q.stderr.split('[')+[''])[1].split(']')[0]
if __name__=='__main__':
    e,s,n=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); C=collections.Counter(); X={}
    with cf.ProcessPoolExecutor(3) as x:
        for r in x.map(work,[(e,i) for i in range(s,s+n)],chunksize=16): C[r[1:]]+=1; X.setdefault(r[1:],[]).append(r[0])
    for k,v in C.most_common(): print(v,'good' if k[0] else 'BAD',*k[1:],X[k][:5],'  <-- WRONG' if not k[0] and not k[1] else '')
    if len(sys.argv)>4:
        for k in X:
            if k[0] and k[1]: print(src(prog(X[k][0])))
