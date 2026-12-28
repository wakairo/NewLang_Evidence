"""runboth.py OLD NEW CORPUS SAME.tsv: for the programs whose C differs in the output of ../cycle20-sets/same.py and which have a `main`,
both C files are built with ASan and UBSan and run (10 s); exit code, output and the kind of a report must agree. A stop on purpose (assert) counts as an answer."""
import sys,re,subprocess,pathlib,tempfile,collections
from concurrent.futures import ThreadPoolExecutor
OLD,NEW,C,TSV=sys.argv[1:5]
def one(l):
    f=pathlib.Path(C)/l[0]/(l[1]+'.nl'); s=f.read_bytes()
    if not re.search(rb'\bfn main\(',s) or b'extern(c)' in s: return l,None,None
    R=[]
    for c in(OLD,NEW):
        with tempfile.TemporaryDirectory() as d:
            q=subprocess.run([c,'--emit-c17-to','o.c',str(f)],cwd=d,capture_output=True)
            if q.returncode: R.append('no C'); continue
            q=subprocess.run(['gcc','-std=gnu17','-w','-O1','-fsanitize=address,undefined','-fno-sanitize-recover=all','o.c','-o','o'],cwd=d,capture_output=True,text=True)
            if q.returncode: R.append('gcc '+q.stderr[:200]); continue
            try: q=subprocess.run(['./o'],cwd=d,capture_output=True,text=True,errors='replace',timeout=10,stdin=subprocess.DEVNULL); R.append((q.returncode,q.stdout,(re.findall(r'runtime error: [^\n]*|ERROR: \w+: [\w-]+',q.stderr) or [''])[0]))
            except subprocess.TimeoutExpired: R.append('time')
    return l,R[0],R[1]
L=[l.rstrip('\n').split('\t') for l in open(TSV)]; L=[l for l in L if 'C' in l[2].split(':')[-1].split('+')]; n=collections.Counter()
with ThreadPoolExecutor(4) as x:
    for l,a,b in x.map(one,L):
        n['C differs']+=1
        if a is None: n['no main']+=1; continue
        n['run']+=1; n['same']+=a==b; n['a report of a sanitizer']+=isinstance(b,tuple) and bool(b[2]); n['no answer, both']+=a==b and isinstance(a,str)
        if a!=b: print('DIFFERENT',l[:2],a,b)
print(dict(n))
