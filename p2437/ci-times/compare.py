import re,json,sys,statistics as st,glob
def T(p):
    d={}
    for l in open(p,errors='replace'):
        m=re.search(r'Test +#\d+: (\S+) \.*[ *]*(\w+) +([\d.]+) sec',l)
        if m: d[m[1]]=float(m[3])
    return d
lim={t['name']:next((p['value'] for p in t['properties'] if p['name']=='TIMEOUT'),None) for t in json.load(open('asan.json'))['tests']}
base=[T(p) for p in sys.argv[2].split(',')]; new=T(sys.argv[1])
b={}
for d in base:
    med=1
    for k,v in d.items(): b.setdefault(k,[]).append(v)
r=[new[k]/st.mean(b[k]) for k in new if k in b and st.mean(b[k])>3]; M=st.median(r); print('machine',M,len(new))
out=[]
for k,v in new.items():
    o=st.mean(b[k]) if k in b else None; L=lim.get(k)
    n=v/M
    if L and v>5 and (n/L>.5 or v/L>.6 or (o and n/o>1.6 and v>12)): out.append((n/L,k,o,round(v,1),round(n,1),L,round(n/o,2) if o else None))
for x in sorted(out,reverse=True): print('%.2f %s base=%s new=%s norm=%s limit=%s ratio=%s'%x)
