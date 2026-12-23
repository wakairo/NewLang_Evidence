# every .nl in the repo with a link: rename the fields and the type, compare verdict and native use
import glob,re,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
from collections import Counter
nl=sys.argv[1]
W={'next':'fwd','prev':'bwd','child':'kid','payload':'val'}
def run(t,i):
  f=f'/tmp/w/m/ren{i}.nl'; open(f,'w').write(t); p=subprocess.run([nl,f],capture_output=True,text=True)
  m=re.search(r'\[([A-Z0-9-]+)\]',p.stderr); return 'ok' if not p.returncode else m and m[1]
fs=[f for f in glob.glob('/home/user/NewLang_Compiler/tests/**/*.nl',recursive=True) if 'Option<ptr<' in open(f,errors='replace').read()]
def one(a):
  i,f=a; t=open(f).read(); u=re.sub(r'\b(next|prev|child|payload)\b',lambda m:W[m[0]],t)
  return f,run(t,f'a{i%64}-{i}'),run(u,f'b{i%64}-{i}')
c=Counter()
for f,a,b in ThreadPoolExecutor(3).map(one,enumerate(fs)):
  c[a==b,a=='ok']+=1
  if a!=b: print(f.split('tests/')[1],a,b)
print(len(fs),c)
