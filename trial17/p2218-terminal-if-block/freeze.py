from pathlib import Path
import json, hashlib
root=Path(__file__).resolve().parent
folder=root/'source/tests/p2099'
out=root/'first'
data=json.loads((folder/'freeze.json').read_text())
def save(name,s,**expected):
    src=s.encode()
    (out/(name+'.nl')).open('xb').write(src)
    return dict(name=name,bytes=len(src),sha256=hashlib.sha256(src).hexdigest(),**expected)
rows=[]
for name,row in data.items():
    s=(folder/(name+'.nl')).read_text()
    assert hashlib.sha256(s.encode()).hexdigest()==row['source_sha256']
    desc=dict(condition=row['taken']==0,taken=row['taken'],normal=row['normal_arm'],returned=row['short'],writes=int(not row['short']),continued=not row['short'])
    assert desc['returned']==(desc['taken']!=desc['normal'])
    rows.append(save(name,s,**desc,index=0,init=[43,219],post=[43 if row['short'] else 173,219],old=None if row['short'] else 43))
    if row['form']!='unrendered':continue
    sib=s.replace('{ return unit; }','{ { return unit; } }').replace('DecoderCell','Route').replace('value: u8, neighbour: u8','neighbour: u8, value: u8').replace('value: u8(43), neighbour: u8(219)','neighbour: u8(211), value: u8(67)').replace('u8(173)','u8(181)')
    rows.append(save(name.replace('unrendered','deep'),sib,**desc,index=1,init=[211,67],post=[211,67 if row['short'] else 181],old=None if row['short'] else 67))
    if name=='then-unrendered-29':
        rows.append(save('wrong-type',s.replace('return unit;', 'return u8(11);'),reject='P9-RETURN-TYPE'))
        rows.append(save('loan-exit',s.replace('|target| replace','|target| return unit; replace'),reject='P9-RETURN-CONTEXT'))
(out/'oracle.json').open('x').write(json.dumps(rows,indent=2)+'\n')
for r in rows:print(r['name'],r['bytes'],r['sha256'])
