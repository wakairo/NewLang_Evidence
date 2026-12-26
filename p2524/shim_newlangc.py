#!/usr/bin/env python3
import sys,subprocess,os,hashlib,re
a=sys.argv[1:]
src=a[-1] if a and a[-1].endswith(('.nl','.pank')) else None
if src and os.path.exists(src):
    for m in (['--check'],[]):
        r=[subprocess.run([f'/home/user/w/{K}/newlangc',*m,src],capture_output=True) for K in('b0','b')]
        g=lambda q:(q.returncode,re.findall(rb'\[([\w-]+)\]',q.stderr)[:1])
        if g(r[0])!=g(r[1]):
            t=open(src).read(); h=hashlib.md5((t+str(m)).encode()).hexdigest()[:8]
            p=f"/home/user/w/shim/log/{os.environ.get('T','x')}-{os.path.basename(os.path.dirname(os.path.abspath(src)))}-{os.path.basename(src)}-{'check' if m else 'c17'}"
            open(p,'w').write(f"{g(r[0])} -> {g(r[1])}\n{r[1].stderr.decode()}\n{t}")
os.execv('/home/user/w/b0/newlangc',['/home/user/w/b0/newlangc']+a)
