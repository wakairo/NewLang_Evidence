"""Authoring aid: runs one test function of a large program with its texts passed from C."""
import re,sys,pathlib,subprocess
import os; EX=int(os.environ.get('EX','0'))
src=pathlib.Path(sys.argv[1]).read_text(); fn=sys.argv[2]; ret=sys.argv[3]; nargs=int(sys.argv[4])
drop=dict(a.split('=>',1) for a in sys.argv[5:])
for a,b in drop.items(): assert a in src,a; src=src.replace(a,b)
items=re.split(r'(?m)^(?=(?:fn|struct|sum) )',src)
types=[x for x in items if x.strip() and not x.startswith('fn ')]; fns={re.match(r'fn (\w+)',x).group(1):x for x in items if x.startswith('fn ')}
seen=[];todo=[fn]
while todo:
    a=todo.pop()
    if a in seen: continue
    seen.append(a); todo+=[c for c in re.findall(r'\b(\w+)\(',fns[a]) if c in fns]
body=''.join(fns[k] for k in fns if k in seen)
used=[t for t in types if re.search(r'\b%s\b'%re.match(r'\w+ (\w+)',t).group(1),body+''.join(x for x in types if x is not t))]
args=', '.join(('nonnull a%d: span<read,u8>'%i if i<nargs else 'a%d: u8'%i) for i in range(nargs+EX))
out=''.join(used)+body+'export(c) fn probe(%s) -> %s { %s(%s) }\n'%(args,ret,fn,', '.join('a%d'%i for i in range(nargs+EX)))
import os; os.makedirs("/tmp/vals/"+fn,exist_ok=True); pathlib.Path('/tmp/vals/'+fn+'/p.nl').write_text(out)
r=subprocess.run(['/home/user/build-main/newlangc','--emit-c-library','/tmp/vals/'+fn+'/p','/tmp/vals/'+fn+'/p.nl'],capture_output=True,text=True)
print(fn,'lines',out.count('\n'),'rc',r.returncode,(r.stderr+r.stdout)[:300]); sys.exit(r.returncode)
