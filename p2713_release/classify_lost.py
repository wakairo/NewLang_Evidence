import sys; exec(open('/tmp/o/f2713/lost.py').read().split("k=collections")[0])
k=collections.Counter(); rest=[]
for s,a,P in L:
    if not a: continue
    hit=False
    for m in (dict(ret=99),dict(brk=99),dict(ret=99,brk=99)):
        Q={**P,**m}
        if not g['bad'](Q): continue
        p='/dev/shm/z.nl'; open(p,'w').write(g['text'](Q))
        if subprocess.run([sys.argv[1],'--check',p],capture_output=True).returncode==0: hit=True
    k[hit]+=1
    if not hit: rest.append((s,P))
print(k); [print(*r) for r in rest]
