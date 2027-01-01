"""PR 2669 8fbee0a3 の差分：持ち主の match の両腕が、持ち主の無い札（と数）を返す。検査、Cの生成、出た値を、Pythonで計算した答えと比べる。python3 emptysum69.py newlangc…"""
import sys,os,subprocess,tempfile,collections,itertools,run,giveback69 as g
from concurrent.futures import ThreadPoolExecutor
T={'札だけ3つ':'sum R { Vacant, Busy, Sealed(Claim), }','数つき':'sum R { Vacant, Denied(u8), Sealed(Claim), }','札2つ':'sum R { Vacant, Sealed(Claim), }','Copyだけ':'sum R { Vacant, Denied(u8), }'}
V={'札だけ3つ':[('R::Vacant',lambda c,d:0),('R::Busy',lambda c,d:60),('if (c) { R::Busy } else { R::Vacant }',lambda c,d:60 if c else 0),('if (d) { R::Busy } else { R::Busy }',lambda c,d:60)],
'数つき':[('R::Vacant',lambda c,d:0),('R::Denied(u8(1))',lambda c,d:11),('R::Denied(u8(2))',lambda c,d:12),('R::Denied(u8(200))',None),('R::Denied(if (c) { u8(1) } else { u8(3) })',lambda c,d:11 if c else 13),('if (c) { R::Denied(u8(1)) } else { R::Vacant }',lambda c,d:11 if c else 0),('k0',lambda c,d:12 if d else 13)],
'札2つ':[('R::Vacant',lambda c,d:0),('if (c) { R::Vacant } else { R::Vacant }',lambda c,d:0),('k0',lambda c,d:0)]}
V['Copyだけ']=V['数つき']
DRV=run.DRV.replace('(void)r; }','if(live==0)printf("%d %d %u\\n",f,q,r); }')
L=[]
for t,vs in V.items():
  own=t!='Copyだけ'
  for (r1,e1),(r2,e2) in itertools.product(vs,repeat=2):
    for inp in('確保','入り','分からない','入り 置き直し'):
      for cut in(0,1):
        k0={'数つき':'let k0 = R::Denied(if (d) { u8(2) } else { u8(3) }); ','Copyだけ':'let k0 = R::Denied(if (d) { u8(2) } else { u8(3) }); ','札2つ':'let k0 = R::Vacant; '}.get(t,'')
        arms=f'Vacant => {{ {r1} }}, Sealed(z) => {{ let o1 = shut(z); {r2} }},'
        src={'確保':'open(u8(5))','入り':'k1','分からない':'k1','入り 置き直し':'k1'}[inp]
        pre={'確保':'let o0 = shut(a); ','入り':'let k1 = Cabinet::Sealed(a); ','分からない':'let k1 = if (d) { Cabinet::Sealed(a) } else { let o0 = shut(a); Cabinet::Vacant }; ','入り 置き直し':'let k1 = if (d) { Cabinet::Sealed(a) } else { Cabinet::Sealed(a) }; '}[inp]
        use='match y { Vacant => { u8(0) }, '+('Busy => { u8(60) }, ' if t=='札だけ3つ' else '')+('Denied(n) => { let w = Array<u8,4> { u8(10), u8(11), u8(12), u8(13) }; loan_read(w) { |q| read(element(array_span(q), usize(n))) } }, ' if t in('数つき','Copyだけ') else '')+('Sealed(z2) => { let o2 = shut(z2); o2 }, ' if own else '')+'}'
        H=g.H+T[t]+'\n'
        if cut: H+=f'fn mid(k: Cabinet, c: bool, d: bool) -> R {{ {k0}match k {{ {arms} }} }}\n'; body=f'{pre}let y = mid({src}, c, d); {use}'
        else: body=f'{k0}{pre}let y = match {src} {{ {arms} }}; {use}'
        bad=(e1 is None and inp in('確保','分からない')) or e2 is None
        def exp(f,c,d,e1=e1,e2=e2,inp=inp):
            if f==0: return 0
            s=(f!=1) if inp=='確保' else d if inp=='分からない' else True
            e=e2 if s else e1
            return None if e is None else e(c,d)
        L.append((f'{t} {r1} ／ {r2} {inp} {"関数" if cut else "その場"}','悪' if bad else '良',H+f'export(c) fn go(c: bool, d: bool) -> u8 {{ match open(u8(2)) {{ Vacant => {{ u8(0) }}, Sealed(a) => {{ {body} }}, }} }}\n'+g.TAIL,exp))
def one(k,x):
    n,lb,t,exp=x
    with tempfile.TemporaryDirectory() as D:
        open(D+'/x.nl','w').write(t); os.mkdir(D+'/o'); q=subprocess.run([k,'--check',D+'/x.nl'],capture_output=True,text=True); l=subprocess.run([k,'--emit-c-library',D+'/o/x',D+'/x.nl'],capture_output=True,text=True)
        m=q.stderr+l.stderr; m=m[m.find('[')+1:m.find(']')] if '[' in m else ''; r=''
        if l.returncode==0:
            open(D+'/o/d.c','w').write(DRV); z=subprocess.run(['gcc-14','-g','-w','-fsanitize=address,undefined','-fno-sanitize-recover=all','-Wl,--wrap=malloc,--wrap=calloc,--wrap=free','x.c','d.c','-o','d'],cwd=D+'/o',capture_output=True,text=True)
            if z.returncode: r='!!! BADC'
            else:
                e=subprocess.run([D+'/o/d'],capture_output=True,text=True); r='動いた' if e.returncode==0 else '!!! 壊れた'
                for s in e.stdout.split('\n') if e.returncode==0 else []:
                    if s and exp(int(s.split()[0]),int(s.split()[1])&1,int(s.split()[1])>>1)!=int(s.split()[2]): r='!!! 値が違う '+s; break
        return q.returncode,l.returncode,m,r
if __name__=='__main__':
    ks=sys.argv[1:]
    with ThreadPoolExecutor(4) as p: R=list(p.map(lambda x:[one(k,x) for k in ks],L))
    for i,k in enumerate(ks):
        c=collections.Counter(); ex=collections.defaultdict(list)
        for x,r in zip(L,R):
            q=r[i]; c[x[1]+('受理' if q[0]==0 else '断る')]+=1
            if x[1]=='悪' and q[0]==0: ex['!!! 誤受理'].append(x[0])
            if '!!!' in q[3]: ex[q[3][:14]].append(x[0])
            if (q[0]==0)!=(q[1]==0): ex['食い違い '+q[2]].append(x[0])
            if x[1]=='良' and q[0]: ex['良 '+q[2]].append(x[0])
            if i and r[0][0]==0 and q[0]: ex['失う（検査） '+x[1]+q[2]].append(x[0])
            if i and r[0][1]==0 and q[1]: ex['失う（両方） '+x[1]+q[2]].append(x[0])
        print(k,len(L),dict(c))
        for a,b in sorted(ex.items()): print('  ',a,len(b),b[:4])
