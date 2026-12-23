import subprocess,sys,pathlib,concurrent.futures as cf,os,tempfile,collections,re
NC=os.environ.get("NC","/tmp/fe/newlangc")
L=" loop (zz = usize(0)) { if (zz < usize(2)) { continue(zz + usize(1)); } else { break unit; } }; "
def chk(src,i):
    p=f"/tmp/ins/{os.getpid()}_{i}.nl"; open(p,"w").write(src)
    r=subprocess.run([NC,"--check",p],capture_output=True,text=True,timeout=60); os.unlink(p)
    m=re.search(r"\[([A-Z0-9-]+)\]",r.stderr); return r.returncode, m.group(1) if m else ""
def one(f):
    out=[]
    s=pathlib.Path(f).read_text(errors="ignore")
    if len(s)>20000: return out
    try:
        if chk(s,0)[0]: return out
        for i,ch in enumerate(s):
            if ch==";" :
                r,c=chk(s[:i+1]+L+s[i+1:],i); out.append((c or "OK",f,i))
    except Exception as e: out.append(("EXC",f,str(e)[:50]))
    return out
if __name__=="__main__":
    os.makedirs("/tmp/ins",exist_ok=True)
    fs=[l.strip() for l in sys.stdin]
    C=collections.Counter(); ex=collections.defaultdict(list)
    with cf.ProcessPoolExecutor(4) as p:
        for o in p.map(one,fs,chunksize=4):
            for c,f,i in o: C[c]+=1; ex[c].append((f,i))
    print(C)
    for c in ("P14-LOOP-STATE","P3-INTERNAL","P14-LOOP-PRECISION","USIZE-ADDITION-PRECISION"):
        seen=set()
        for f,i in ex[c]:
            if f not in seen: seen.add(f); print(c,f,i,len(ex[c])) if len(seen)<25 else 0
