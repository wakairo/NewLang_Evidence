import re,glob,json,sys
names={l.split()[0]:l for l in '''157592377406 PR-Clang
157592377886 PR-GCC
157592377926 PR-ASanB
157592378025 PR-UBSan
157592378032 PR-ASanA
157592378116 PR-Release
157592378372 PR-ASanHeavy
157592376282 PR-Frontend
157490042697 prev-GCC
157490043223 prev-UBSan
157490043253 prev-ASanHeavy
157490043316 prev-ASanA
157490043343 prev-Clang
157490043378 prev-Release
157490043490 prev-ASanB
157621630174 main-Clang
157621630423 main-ASanB
157621630643 main-GCC
157621630681 main-Release
157621630694 main-ASanHeavy
157621630718 main-UBSan
157621630795 main-ASanA'''.splitlines()}
inv={t['name']:dict((p['name'],p['value']) for p in t['properties']) for t in json.load(open('/tmp/w/log/a/inventory.json'))['tests']}
P=re.compile(r'Test\s+#\d+:\s+(\S+)\s+\.*\s*(Passed|\*\*\*\w+)\s+([\d.]+) sec')
T={}
for j,l in names.items():
    for m in P.finditer(open(f'/tmp/w/log/{j}.txt').read()): T.setdefault(m[1],{})[l.split()[1]]=float(m[3])
rows=[]
for n,d in T.items():
    lim=inv.get(n,{}).get('TIMEOUT',1500)
    normal={k:v for k,v in d.items() if k!='main-ASanB'}
    if not normal: normal=d
    k=max(normal,key=normal.get); rows.append((normal[k]/lim,n,lim,k,normal[k],d.get('main-ASanB')))
rows.sort(reverse=True)
if __name__=='__main__':
    print(len(T),sum(len(d) for d in T.values()))
    for r in rows[:60]: print('%.2f %s limit=%g %s=%.0f slowB=%s'%r)
