import sys,subprocess,runpy
sys.path.insert(0,'/home/user/NewLang_Compiler/tests/p1393')
import retained_live as R, glob, inspect
import json,hashlib
srcs=[]
from pathlib import Path
want={"1eab0d6c41d9066e907538ad6d42884eddd52360d130c5237dfb36b01016b255":True,"294bcf1bbb75e76c46768484826d2873480d478e139a12df73f28b4cdc4da879":False}
for p in Path('/home/user/NewLang_Compiler/tests').rglob('*.nl'):
    h=hashlib.sha256(p.read_bytes()).hexdigest()
    if h in want:
        w=want.pop(h); t=p.read_text(); c=[('BASE','',t)]+list(R.negative_sources(t))
        if w: c+=list(R.shared_writer_negatives(t))
        srcs+=[(('w-' if w else 'l-')+n,d,s) for n,d,s in c]
for p in sorted(Path('/home/user/NewLang_Compiler/tests/p1387/sources').glob('N-*.nl')): srcs.append((p.stem,'',p.read_text()))
for n,d,s in srcs:
    f=f'/tmp/w/f/p1393/{n}'; open(f+'.nl','w').write(s)
    r=subprocess.run(['/tmp/w/n1',f+'.nl'],capture_output=True,text=True)
    if r.returncode: 
        g=r.stderr[r.stderr.index('['):r.stderr.index(']')+1]; print(n,d,'->',g if g!=f'[{d}]' else 'same'); continue
    open(f+'.c','w').write(r.stdout); out=[]
    c=subprocess.run(['/tmp/w/bin/gcc','-std=c17','-Wall','-Wextra','-Werror','-pedantic-errors','-O2','-fsanitize=address,undefined','-Wl,--wrap=malloc',f+'.c','/tmp/w/f/wrap.c','-o',f+'.x'],capture_output=True,text=True)
    if c.returncode: print(n,'CC',c.stderr[:300]); continue
    for k in range(0,9):
        x=subprocess.run([f+'.x'],env={'K':str(k)},capture_output=True,text=True); out.append(x.returncode)
    print(n,d,'-> ACCEPTED native',out)
