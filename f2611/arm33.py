import json,subprocess,collections,re
c=collections.Counter()
for g in('mix','refs','refs-big'):
    J=json.load(open(f'/tmp/w/n33/{g}{"-t1" if g=="mix" else ""}.json'))
    for g,s,r in J:
        for q in r['b'][1]:
            if q in r['m'][1]: continue
            T=open(f'/tmp/w/n33/{g}-{s}.nl').read().split('\n'); i=int(q[0])-1; l=T[i]; j=l.index('{',int(q[3])-1)
            if 'false' in q[4][:22]:
                d=0
                for z in range(j,len(l)):
                    d+=(l[z]=='{')-(l[z]=='}')
                    if d==0: break
                j=l.index('{',z)
            T[i]=l[:j+1]+' let zz9 = usize(0) - usize(1);'+l[j+1:]; open('arm.nl','w').write('\n'.join(T)); o=[]
            for k in('main-b','v1-b','v1-e'):
                p=subprocess.run([f'/tmp/c/{k}/newlangc','--check','arm.nl'],capture_output=True,text=True); n=any(int(m)==i+1 for m in re.findall(r':(\d+):\d+-\d+:\d+: note\[UNEN',p.stderr)); e=re.search(r'error\(\w+\)\[([^\]]+)',p.stderr); o.append('断る '+e[1] if p.returncode else '通す、注意'+('あり' if n else 'なし'))
            c[(g,*o)]+=1
for k,v in c.items(): print(v,k)
