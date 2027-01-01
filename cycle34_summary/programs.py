import subprocess,collections as C,re,sys
from concurrent.futures import ThreadPoolExecutor
F=[l.split('\t')[0].strip() for l in open(sys.argv[1])]
def g(f):
    a=subprocess.run(['/tmp/len3',f],capture_output=True)
    if a.returncode: return f,'not',a.returncode,''
    c=subprocess.run(['/tmp/only7',f],capture_output=True,text=True)
    return f,'ok',c.returncode,(re.findall(r'\[([A-Z0-9-]+)\]',c.stderr) or [''])[0] if c.returncode else ''
R=list(ThreadPoolExecutor(4).map(g,F)); print(C.Counter(r[1:3] for r in R)); print(C.Counter(r[2:] for r in R if r[1]=='ok').most_common(20))
open(sys.argv[2],'w').write(''.join('%s\t%s\t%s\t%s\n'%(r[1],r[2],r[3],r[0]) for r in R))
