import sys,subprocess,tempfile
sys.argv=['x','/tmp/m/upb/newlangc','0','0']+sys.argv[1:]
exec(open('/tmp/m/nestfuzz.py').read().split('c=Counter()')[0])
def o(s):
    t=loop(gen(s))+'fn main() -> unit { unit }\n'
    with tempfile.NamedTemporaryFile('w',suffix='.nl') as f:
        f.write(t);f.flush()
        q=[subprocess.run([c,'--check',f.name],capture_output=True,text=True) for c in('/tmp/m/new2',C)]
    return tuple(x.stderr.split('[')[1].split(']')[0] if x.returncode else 'ok' for x in q),s,t
with ThreadPoolExecutor(4) as x: R=list(x.map(o,range(5000,5000+int(sys.argv[4]))))
print(Counter(r[0] for r in R).most_common())
for r in sorted((r for r in R if r[0][0]!=r[0][1] and 'ok' in r[0]),key=lambda r:(r[0][1]=='ok',len(r[2])))[:3]: print(r)
