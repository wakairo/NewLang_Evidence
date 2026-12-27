"""usage: pub2.py OLD NEW PART PARTS OUT : public programs, verdict+diagnostics under both compilers, C with numbers renamed"""
import json,glob,os,subprocess,sys
sys.path.insert(0,'/tmp/p18')
from norm import norm
A,B,P,N,O=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]
k=n=ok=v=c=0; o=open(O,'w')
for f in sorted(glob.glob('/home/user/w/p2567/pub/*.jsonl')):
    for i,l in enumerate(open(f)):
        d=json.loads(l)
        if 'source' not in d: continue
        k+=1
        if k%N!=P: continue
        a,b=[subprocess.run([x,'/dev/stdin'],input=d['source'],capture_output=True,text=True) for x in(A,B)]
        n+=1; ok+=not b.returncode
        if (a.returncode,a.stderr)!=(b.returncode,b.stderr): v+=1; o.write(f"V {f} {i} {a.returncode} {b.returncode} {b.stderr[:150]!r}\n"); o.flush()
        elif a.stdout!=b.stdout and norm(a.stdout)!=norm(b.stdout): c+=1; o.write(f"C {f} {i}\n"); o.flush()
o.write(f"END {n} accepted {ok} verdict {v} ctext {c}\n")
