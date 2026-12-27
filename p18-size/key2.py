import subprocess,os
for f in 'web twice book calls-2x8 calls-3x5'.split():
    L=subprocess.run(['/tmp/p18/b/newlangc','--check',f'/home/user/w/p2567/scale/{f}.nl'],capture_output=True,text=True,env={**os.environ,'XK':'1'}).stderr.splitlines()
    row=[]
    for defonly in (0,1):
        for plain in (0,1):
            left=0; seen=set(); skip=None; st=[]
            D=E=0
            for l in L:
                w=l.split()
                if not w: continue
                if w[0]=='K>':
                    d=int(w[1]); k=(w[2],w[3]); ok=(not plain or w[5]=='0') and (not defonly or w[4]=='1'); del st[d:]; st.append((k,ok))
                    D+=w[4]=='1'; E+=w[4]=='0'
                    if skip is not None and d>skip: continue
                    skip=None
                    if ok and k in seen: skip=d
                    else: left+=1
                elif w[0]=='K<':
                    d=int(w[1]); k,ok=st[d]
                    if w[3]=='0': seen.add(k)
                    if skip==d: skip=None
            row.append(left)
    print(f"{f:10} def {D} entry {E} | left: all {row[0]}, all plain {row[1]}, def only {row[2]}, def plain {row[3]}")
