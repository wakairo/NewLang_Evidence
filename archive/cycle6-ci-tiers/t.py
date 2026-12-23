import re,glob,collections,json
P=re.compile(r'Test\s+#\d+:\s+(\S+)\s+\.+\s*Passed\s+([\d.]+) sec')
J={}
for f in glob.glob('log.*'):
    n=f[4:]; d=dict((a,float(b)) for a,b in P.findall(open(f,errors='replace').read()))
    if 'NON-REQ' in n or not d: continue
    k='ASan' if n.startswith('ASan') else 'UBSan' if n.startswith('UBSan') else n[:12]
    J.setdefault(k,{}).update(d)
json.dump(J,open('times.json','w'))
oom=lambda n:bool(re.search('rollback|oom|named|fault',n))
for k,d in J.items(): print(k,len(d),round(sum(d.values())),'oom',sum(map(oom,d)),round(sum(v for n,v in d.items() if oom(n))))
