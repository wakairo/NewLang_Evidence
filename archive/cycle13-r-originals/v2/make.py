import json,re
OLD="fn unrelated_twice(x: u16) -> m16 {\n    m16(x) + m16(x)\n}\n"; NEW="fn unrelated_twice(x: m16) -> m16 {\n    x + x\n}\n"
M=[]
for e in json.load(open('orig/manifest.json')):
    if e['group'][0]=='A' and e['id'].split('-')[1] in('dj','u'):
        s=open('orig/'+e['file']).read(); assert s.count(OLD)==1
        s=s.replace(OLD,NEW); e=dict(e,id=e['id']+'2',file=e['id']+'2.nl')
        open('v2/orig/'+e['file'],'w').write(s); M.append(e)
json.dump(M,open('v2/orig/manifest.json','w'),ensure_ascii=False,indent=1); print(len(M))
