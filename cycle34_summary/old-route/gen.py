import subprocess,sys,collections as C
c=C.Counter(); L=[]
for f in open('/tmp/gen').read().split():
    f=f if f[0]=='/' else '/home/user/w/wt_c20/'+f
    r=subprocess.run([sys.argv[1],f],capture_output=True,text=True,errors='replace'); k=r.stderr.split('\n')[0].split('[')[-1][:80] if r.returncode else 'ok'; c[k]+=1
    if 'starts at' not in k and r.returncode: L.append(f)
print(c); print('\n'.join(L[:12]))
