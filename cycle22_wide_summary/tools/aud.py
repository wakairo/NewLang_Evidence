import sys,json,subprocess,concurrent.futures as cf,collections
n=sys.argv[1]; fs=[l.strip() for l in open(sys.argv[2])]
def one(f):
    try: r=subprocess.run([n,'--audit-summaries',f],capture_output=True,timeout=100)
    except subprocess.TimeoutExpired: return f,'T',None
    o=r.stdout.rsplit(b'\n',2)
    try: return f,r.returncode,json.loads(o[-2])
    except Exception: return f,r.returncode,None
c=collections.Counter();out=open(sys.argv[3],'w');calls=tw=0
with cf.ThreadPoolExecutor(4) as ex:
    for f,rc,t in ex.map(one,fs):
        c[rc]+=1
        if t:
            calls+=t['compared'];tw+=t.get('told_wide',0)
            if t.get('told_wide'): print('W',t['told_wide'],f,file=out)
        if rc not in(0,3,4) or t and (t['wrong'] or t['denied']): print('BAD',rc,f,t and (t['wrong'],t['denied']),file=out)
print(c,calls,tw,file=out)
