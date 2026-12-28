"""The verdict, the diagnostics and the C that c0 and nb emit. python3 emit.py SHARD [LIMIT]"""
import sys,subprocess,json,collections,tempfile,os,glob
P=int(sys.argv[1]); N=int(sys.argv[2]) if len(sys.argv)>2 else 1<<60
t=open('orc.py').read(); a=t.index('def '+'srcs'); b=t.index('def '+'run'); exec(t[a:b])
D=tempfile.mkdtemp(); c=collections.Counter()
def run(b,lib,s):
    f=D+'/in.nl'; o=D+'/out.c'; open(f,'w',errors='replace').write(s)
    if os.path.exists(o): os.remove(o)
    r=subprocess.run([f'./{b}/newlangc','--emit-c-library',o,f] if lib else [f'./{b}/newlangc',f],capture_output=True)
    return r.returncode,r.stdout+(open(o,'rb').read() if os.path.exists(o) else b''),r.stderr
for k,(n,s) in enumerate(srcs()):
    if k%4!=P or k>=N: continue
    lib='export(c)' in s; a=run('c0',lib,s); b=run('nb',lib,s)
    c['n']+=1; c['library']+=lib; c['ok']+=a[0]==0; c['library ok']+=lib and a[0]==0; c['bytes']+=len(a[1])
    if a[0]!=b[0]: c['verdict']+=1; print('VERDICT',n,a[0],b[0],a[2][:150],b[2][:150],flush=True)
    elif a!=b: c['differs']+=1; print('DIFF',n,a[0],a[2][:100],b[2][:100],flush=True)
print('END',dict(c),flush=True)
