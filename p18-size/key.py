import sys
ndep=0
for f in 'web twice book calls-2x8 calls-3x5'.split():
    import subprocess,os
    r=subprocess.run(['/tmp/p18/b/newlangc','--check',f'/home/user/w/p2567/scale/{f}.nl'],capture_output=True,text=True,env={**os.environ,'XK':'1'})
    ndep=0; tot=left=hit=0; seen=set(); skip=None; pairs={}; st=[]; out=set(); fn=0
    allin=set()
    for l in r.stderr.splitlines():
        w=l.split()
        if not w: continue
        if w[0]=='K>':
            d=int(w[1]); k=(w[2],w[3]); tot+=1; del st[d:]; st.append(k); allin.add(k)
            if skip is not None and d>skip: continue
            skip=None
            if k in seen: hit+=1; skip=d
            else: left+=1
        elif w[0]=='K<':
            d=int(w[1]); k=st[d]; dep=w[3]=="1"; ndep=globals().get("ndep",0)+dep; (None if dep else seen.add(k)); out.add((k[0],w[2])); pairs.setdefault(k,set()).add(w[2])
            if skip==d: skip=None
    amb=sum(len(v)>1 for v in pairs.values())
    print(f"{f:10} checks {tot:6} with key {left:5} ({hit} answers used) distinct in {len(allin)} distinct out {len(out)} functions {len({k[0] for k in allin})} same-in-different-out {amb} caller-dependent {ndep}")
