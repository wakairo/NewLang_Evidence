import sys,subprocess; a=sys.argv; sys.argv=["f",a[1],"0","0"]+a[3:]
import fuzz, itertools
for sd in a[2].split(","):
    prog,r=fuzz.build(int(sd))
    if fuzz.BREAK: fuzz.damage(prog,r)
    src=fuzz.text(prog,[(c,None) for c in itertools.product((True,False),repeat=3)]); open(f"s{sd}.nl","w").write(src)
    q=subprocess.run([a[1],"--check",f"s{sd}.nl"],capture_output=True,text=True).stderr
    print(q[:200]); 
    try: n=int(q.split(":")[1]); print("\n".join(src.split("\n")[max(0,n-6):n+4]))
    except Exception: pass
