"""checkemit_all.py NEW OLD NEW.tsv SETS CORPUS: what NEW --check takes (five.py measure NEW gave NEW.tsv) must become C. Prints what does not, with the answer of OLD."""
import subprocess,sys,pathlib,re,tempfile
from concurrent.futures import ThreadPoolExecutor
rows=[l.rstrip('\n').split('\t') for l in open(sys.argv[3])]
ok={(r[0],r[1]) for r in rows if r[4]=='ok'}
fs=[f for d in sys.argv[4:6] for f in pathlib.Path(d).rglob('*.nl') if (f.stem in {k[1] for k in ()} or True)]
names={k[1] for k in ok}; fs=[f for f in fs if f.stem in names]
def one(f):
    t=f.read_text(); lib='export(c)' in t
    out=[]
    for c in sys.argv[1:3]:
        if out and out[0][0]==0: break
        ck=subprocess.run([c,'--check',str(f)],capture_output=True,text=True).returncode if not out else 0
        with tempfile.TemporaryDirectory() as d:
            q=subprocess.run([c,'--emit-c-library' if lib else '--emit-c17-to','l' if lib else 'l.c',str(f)],cwd=d,capture_output=True,text=True)
        out.append((0 if ck else q.returncode,(re.findall(r'\[([A-Z0-9-]+)\]',q.stderr) or [''])[0]))
    return f,lib,out
print(len(fs)); n=0
with ThreadPoolExecutor(4) as x:
    for f,lib,o in x.map(one,fs):
        if o[0][0]: print(f,lib,o); n+=1
print('differ',n)
