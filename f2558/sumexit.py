# 直和の場所（全体・中身・積の欄）へ書いてから、3つの出口のどれかで返す関数（PR 2562 の 36bd5e42）。返った後のタグと中身を古いまま信じないか。
#   python3 sumexit.py newlangc…     答えは、出口ごとに模型で動かして決める。!!! は危険なのに受理
import sys,itertools,collections,re,subprocess,tempfile
from concurrent.futures import ThreadPoolExecutor
O='Option<u8>'; W={'-':'','S5':f'store(D,{O}::Some(u8(5)));','S0':f'store(D,{O}::Some(u8(0)));','N':f'store(D,{O}::None);','p5':'match D { None => { unit }, Some(v) => { store(v,u8(5)); unit }, };','p0':'match D { None => { unit }, Some(v) => { store(v,u8(0)); unit }, };'}
ap=lambda s,w:{'-':s,'S5':5,'S0':0,'N':None,'p5':None if s is None else 5,'p0':None if s is None else 0}[w]
FORM={'nested-ret':'if (c) { if (n < usize(1)) { A return RA; } else { B return RB; } } else { C return RC; }',
'early':'if (c) { A return RA; } else { unit }; if (n < usize(1)) { B return RB; } else { unit }; C RC',
'loop':'loop (i=usize(0)) { if (i < n) { if (c) { A return RA; } else { if (i == usize(3)) { B return RB; } else { unit } }; continue(i + usize(1)); } else { C return RC; } }',
'value':'if (c) { if (n < usize(1)) { A RA } else { B RB } } else { C RC }',
'mixed':'if (c) { A return RA; } else { if (n < usize(1)) { B RB } else { C RC } }'}
RET={'u8':('u8','u8(1)','u8(2)'),'unit':('unit','unit','unit'),'opt':(O,f'{O}::Some(u8(1))',f'{O}::None')}
PROBE={'none':('u8(10) / z','u8(1)',lambda v:v is None),'zero':('u8(1)','u8(10) / k',lambda v:v==0),'some':('u8(1)','u8(10) / z',lambda v:v is not None)}
DST={'whole':(f'd: ref<write,{O}>','d',f'let x=INIT;','x'),'payload-field':(f'd: ref<write,{O}>','d',f'let x=INIT;','x')}
J=[]
for (f,b),(r,(ty,r1,r2)),(d,(p,D,mk,rd)),ini,ws in itertools.product(FORM.items(),RET.items(),DST.items(),(1,None),itertools.product(W,repeat=3)):
    if d!='whole' and r!='u8': continue
    t=re.sub(r'\b(RA|RB|RC|A|B|C)\b',lambda m:{'RA':r1,'RB':r2,'RC':r1,'A':W[ws[0]],'B':W[ws[1]],'C':W[ws[2]]}[m[1]].replace('D',D) if m[1][0]!='R' else {'RA':r1,'RB':r2,'RC':r1}[m[1]],b)
    if 'match d@o' in t: t='let e=d@o; '+t.replace('match d@o','match e')
    end=[ap(ini,w) for w in ws]
    for pr,(a,s,q) in PROBE.items():
        J.append((f'{f}/{r}/{d}/{ini}/{"+".join(ws)}/{pr}',any(map(q,end)),f'struct Q {{ x: u8, y: u8 }}\nsum T {{ Some(Q), None }}\nfn f({p}, c: bool, n: usize)->{ty} {{ {t} }}\nfn go(c: bool, n: usize)->u8 {{ let z=u8(0); {mk.replace("INIT",O+("::Some(u8(1))" if ini else "::None"))} let r=loan_write(x){{|w| f(w,c,n)}}; let y={rd}; match y {{ None => {{ {a} }}, Some(k) => {{ {s} }}, }} }}\nfn main()->unit {{ unit }}\n'))
def prod(t):
    t=t.replace(O,'T').replace("T::Some(u8(1))","T::Some(Q{x:u8(1),y:u8(1)})"); t=re.sub(r'T::Some\(u8\((\d)\)\)',r'T::Some(Q{x:u8(\1),y:u8(1)})',t)
    t=re.sub(r'store\(v,',r'store(v@x,',t); return t.replace('/ k','/ g').replace('Some(k) => { u8(10)','Some(k) => { let g=k@x; u8(10)')
J=[(n,b,prod(t) if '/payload-field/' in n else t) for n,b,t in J]
def run(k,t):
    with tempfile.NamedTemporaryFile('w',suffix='.nl') as h:
        h.write(t); h.flush(); q=subprocess.run([k,'--check',h.name],capture_output=True,text=True); m=re.search(r'\[([\w-]+)\]',q.stderr); return 'OK' if not q.returncode else m[1] if m else 'CRASH'
for k in sys.argv[1:]:
    c=collections.Counter(); w=collections.Counter(); split={}
    with ThreadPoolExecutor(4) as ex:
        for (n,bad,t),r in zip(J,ex.map(lambda j:run(k,j[2]),J)):
            c['危険' if bad else '安全','受理' if r=='OK' else '拒否']+=1; w['危険' if bad else '安全',n.split('/')[0],n.split('/')[2],r]+=1
            if bad and r=='OK' or r=='CRASH': print('!!!',n,r)
            if n.split('/')[0] in('nested-ret','value','mixed'): split.setdefault(n.split('/',1)[1],set()).add(r=='OK')
    print(k,len(J),dict(c),'割れる組',sum(len(s)>1 for s in split.values()),'/',len(split)); [print('  ',*x,y) for x,y in w.most_common(26) if x[0]=='安全']
