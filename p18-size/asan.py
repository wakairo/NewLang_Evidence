import subprocess,glob,collections,sys
from concurrent.futures import ThreadPoolExecutor
F=sorted(glob.glob('/tmp/p18/src/tests/**/*.nl',recursive=True))[int(sys.argv[1])::int(sys.argv[2])]
def one(f):
    try: r=subprocess.run(['/tmp/p18/pa/newlangc',f],capture_output=True,timeout=100)
    except subprocess.TimeoutExpired: return f,'T',b''
    return f,r.returncode,(r.stderr if b'Sanitizer' in r.stderr or b'runtime error' in r.stderr else b'')
with ThreadPoolExecutor(2) as p: R=list(p.map(one,F))
print(len(R),collections.Counter(r[1] for r in R)); print([(r[0],r[2][:300]) for r in R if r[2]][:4])
