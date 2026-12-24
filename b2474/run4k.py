import sys,subprocess,csv,re,os
from concurrent.futures import ThreadPoolExecutor
W='/home/user/w'; N=sys.argv[1]; out=sys.argv[2]; os.makedirs(out,exist_ok=True)
rows=list(csv.DictReader(open(W+'/archive/cycle7/b-join-baseline/manifest.tsv'),delimiter='\t'))
D=re.compile(rb"(\d+):(\d+)[^\n]*?error\(([^)]+)\)\[([^\]]+)\]")
D2=re.compile(rb"error\(([^)]+)\)\[([^\]]+)\]")
def f(r):
    s=r['seed']; e=r['expected']
    if e=='oracle-cap': return [s,e,'oracle-cap','','','']
    p=f"{W}/archive/cycle7/b-frozen-inputs/corpus/{s[:2]}/{s}.nl"
    c=subprocess.run([N,'--check',p],capture_output=True,timeout=60)
    m=D2.search(c.stderr); k,d=(x.decode() for x in m.groups()) if m else ('','')
    pos=re.search(rb":(\d+):(\d+)",c.stderr); pos=pos.group(0).decode()[1:] if pos else ''
    if e!='safe':
        o='ACCEPTED-BAD' if c.returncode==0 else 'bad-intended' if d in r['expected_check_codes'].split('+') else 'bad-other'
        return [s,e,o,k,d,pos]
    if c.returncode: return [s,e,'check-stop',k,d,pos]
    o=f"{out}/{s}.c"
    c=subprocess.run([N,'--contracts=check',p],capture_output=True,timeout=60)
    if c.returncode:
        m=D2.search(c.stderr); k,d=(x.decode() for x in m.groups()) if m else ('','')
        return [s,e,'emit-stop',k,d,'']
    open(o,'wb').write(c.stdout)
    g=subprocess.run(['gcc-14','-std=c17','-pedantic-errors','-O0',o,'-o',o[:-2]],capture_output=True)
    if g.returncode: return [s,e,'host-stop','','','']
    n=subprocess.run([o[:-2]],capture_output=True,timeout=20); os.remove(o);os.remove(o[:-2])
    return [s,e,'native' if n.returncode==0 else 'native-fail','','','']
with ThreadPoolExecutor(4) as ex: R=list(ex.map(f,rows))
csv.writer(open(out+'/results.tsv','w'),delimiter='\t',lineterminator='\n').writerows([['seed','expected','outcome','kind','diag','pos']]+R)
from collections import Counter
for k,v in Counter((r[2],r[3],r[4]) for r in R).most_common(): print(v,k)
