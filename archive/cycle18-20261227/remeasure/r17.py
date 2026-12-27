import subprocess,glob,time,collections
fs=sorted(glob.glob('/tmp/ro/cases/**/*.nl',recursive=True))
r=collections.defaultdict(lambda:[0,0,0]);
for f in fs:
    d=f.split('/')[4]
    o=[]
    for c in ('/tmp/bd6ccd916/newlangc','/tmp/bmix/newlangc'):
        t=time.time()
        p=subprocess.run([c,f],capture_output=True,timeout=300);o.append((p.returncode,p.stderr[:220].decode(),time.time()-t))
    r[d][0]+=1;r[d][1]+=o[0][0]==0;r[d][2]+=o[1][0]==0
    if d=='large' or (d.startswith('bad') and o[1][0]==0) or (not d.startswith('bad') and o[1][0]): print(f[14:],[(a,round(t,1),b[-150:]) for a,b,t in o])
print(dict(r))
