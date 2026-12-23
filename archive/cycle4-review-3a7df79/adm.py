import json,subprocess,os
T='/tmp/c2444/tests/';d=json.load(open(T+'p2437/admitted.json'));os.makedirs('/tmp/ev/adm',exist_ok=True)
import collections;C=collections.Counter()
for p,l in d.items():
  for s in l:
    f=T+p+'/'+s+'.nl'
    if not os.path.exists(f):
      import glob; g=glob.glob(T+p+'/**/'+s.split('/')[-1]+'*.nl',recursive=True); f=g[0] if g else None
    if not f: print('missing',p,s); C['missing']+=1; continue
    r=subprocess.run(['/tmp/nb/newlangc',f],capture_output=True,text=True)
    if r.returncode: print(p,s,'STOP',r.stderr[:150]); C['stop']+=1; continue
    open('/tmp/ev/adm/x.c','w').write(r.stdout)
    r=subprocess.run('gcc -std=c17 -Wall -Wextra -Werror -pedantic -fsanitize=address,undefined /tmp/ev/adm/x.c -o /tmp/ev/adm/x',shell=True,capture_output=True,text=True)
    if r.returncode: print(p,s,'CC',r.stderr[:200]); C['cc']+=1; continue
    try: r=subprocess.run(['/tmp/ev/adm/x'],capture_output=True,text=True,timeout=5).returncode
    except subprocess.TimeoutExpired: r='timeout'
    C[r]+=1
    if r: print(p,s,r)
print(C)
