"""usage: pubw.py OLD NEW PART PARTS OUT"""
import json,glob,os,subprocess,sys,re,collections
A,B,P,N,O=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]
k=0; o=open(O,'w'); c=collections.Counter(); code=lambda r:(re.findall(r'\[([A-Z0-9-]+)\]',r.stderr) or ['ok'])[0]
for f in sorted(glob.glob('/home/user/w/p2567/pub/*.jsonl')):
    for i,l in enumerate(open(f)):
        d=json.loads(l)
        if 'source' not in d: continue
        k+=1
        if k%N!=P: continue
        a,b=[subprocess.run([x,'/dev/stdin'],input=d['source'],capture_output=True,text=True) for x in(A,B)]
        c[a.returncode,b.returncode]+=1
        if a.returncode!=b.returncode: o.write(f"{'NEW' if b.returncode==0 else 'LOST'} {os.path.basename(f)} {i} {code(a)} {code(b)}\n"); o.flush()
        elif a.stderr!=b.stderr: (c.update(["diag"]),o.write(f"DIAG {os.path.basename(f)} {i} {code(a)} {code(b)}\n"))
        elif a.stdout!=b.stdout: (c.update(["ctext"]),o.write(f"CTEXT {os.path.basename(f)} {i}\n"))
o.write(f"END {dict(c)}\n")
