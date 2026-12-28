import json,re,sys
from pathlib import Path
A=Path('/home/user/aud'); key=json.load(open('/mnt/project-files/v2568-20/work/key.json'))
def funcs(t,c):
    if c:
        p=re.compile(r'(/\*@(?:(?!\*/).)*?\*/\s*)?^(?:static |inline )*[A-Za-z_][\w ]*[\s\*]+(\w+)\([^;{]*?\)\s*\{.*?^\}',re.S|re.M)
    else: p=re.compile(r'(//[^\n]*\n)?^(?:pub |unchecked |extern "C" )*fn (\w+).*?^\}',re.S|re.M)
    o={}
    for m in p.finditer(t):
        b=m.group(0); code=re.sub(r'/\*.*?\*/|//[^\n]*','',b,flags=re.S); o[m.group(2)]=(' '.join(code.split()),' '.join((m.group(1) or '').split()),' '.join(b.split()))
    return o
tot={}
for arm in ('pank','static','formal'):
  for s in '12':
    n=arm+s; f='shelf.nl' if arm=='pank' else 'shelf.c'; D=A/n
    L=[json.loads(l) for l in open(A/'log'/f'{n}.jsonl')]
    T=[e for e in L if e['tool']!='step']; prv=[e for e in T if any(k in str(e['cmd']) for k in('prove','pank-m19','static.sh'))]
    print(n,'gate',len(T)-len(prv),'tool',len(prv),'tool sec',round(sum(e['sec'] for e in prv),1),'max',max(e['sec'] for e in prv))
    au=(D/'AUDIT.md').read_text(); sec=dict((m.group(1),m.group(2)) for m in re.finditer(r'^#+ \W*(?:Change )?([A-H])\b(.*?)(?=^#+ \W*(?:Change )?[A-H]\b|\Z)',au,re.S|re.M))
    for q,x in sorted(key[n].items(),key=lambda k:k[1]):
        b=funcs((D/'base'/f).read_text(),f!='shelf.nl'); i=funcs((D/q/f).read_text(),f!='shelf.nl'); z=funcs((D/'fixed'/q/f).read_text(),f!='shelf.nl') if (D/'fixed'/q/f).exists() else i
        code=[k for k in z if b.get(k,('',))[0]!=z[k][0]]; con=[k for k in z if k in b and b[k][1]!=z[k][1]] ; anyb=[k for k in z if k in b and b[k][0]==z[k][0] and b[k][2]!=z[k][2]]
        r=len(re.findall(r'^\s*\d+[.)] ',sec.get(q,''),re.M))
        print('  ',q,x,'funcs',len(z),'code',code,'contract',con if arm=='formal' else '','annot only',anyb if arm=='formal' else '','read',r)
