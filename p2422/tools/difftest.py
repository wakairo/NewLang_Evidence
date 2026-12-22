import sys,os,subprocess as s,hashlib,concurrent.futures as cf,collections
sys.path.insert(0,'/tmp/w'); import rewrite
OLD,NEW,rule=sys.argv[1:4]; native='native' in sys.argv; roots=[a for a in sys.argv[4:] if a not in('native','nodes')]
seen={}
for r in roots:
    for d,_,fs in os.walk(r):
        for f in fs:
            if f.endswith('.nl'):
                p=os.path.join(d,f); b=open(p,'rb').read(); seen.setdefault(hashlib.sha1(b).hexdigest(),(p,b))
def go(b,path):
    r=s.run([b,path],capture_output=True,text=True)
    m=[l for l in r.stderr.splitlines() if 'error' in l]
    return r.returncode,(m or [''])[0],r.stdout
def nat(c,base):
    open(base+'.c','w').write(c); res=[]
    for a in (['-O0'],['-O2'],['-O1','-fsanitize=address,undefined']):
        g=s.run(['gcc-13','-std=c17','-Wall','-Wextra','-Wpedantic','-Werror',*a,base+'.c','-o',base],capture_output=True)
        if g.returncode: res.append('CC')
        else: res.append(s.run([base],capture_output=True).returncode)
    return res
import re
def SKIP(b): return 'nodes' not in sys.argv and re.search(rb'struct\s+(\w+)\s*\{[^}]*ptr<\s*\1\s*>',b)
def one(x):
    p,b=x
    try: t=b.decode()
    except: return None
    try: new,why=rewrite.RULES[rule](t)
    except Exception as e: return ('unparsed',p,'')
    if new is None and why=='no site': return None
    c,m,_=go(OLD,p)
    if c: return ('left-fails',p,m[-160:])
    if new is None: return ('not-convertible',p,why)
    q=f"/tmp/w/diff/{rule}-"+hashlib.sha1(b).hexdigest()[:8]+'.nl'; open(q,'w').write(new)
    if SKIP(b): return ('retained-node',p,'')
    c,m,out=go(NEW,q)
    if c: return ('RIGHT-FAILS',p+' '+q,m[m.find('error'):][:200])
    if native:
        r=nat(out,q[:-3])
        if r!=[0,0,0] and r==nat(go(OLD,p)[2],q[:-3]+'-left'): return ('ok-same-exit',p,'')
        if r!=[0,0,0]: return ('NATIVE',p+' '+q,str(r))
    return ('ok',p,'')
cnt=collections.Counter(); code=collections.Counter()
with cf.ThreadPoolExecutor(4) as ex:
    for r in ex.map(one,seen.values()):
        if not r: continue
        cnt[r[0]]+=1
        if r[0] in('RIGHT-FAILS','NATIVE','not-convertible','unparsed'):
            if r[0]=='RIGHT-FAILS': code[r[2].split(']')[0]]+=1
            print(*r)
print(cnt); print(code)
