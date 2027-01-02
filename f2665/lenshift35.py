"""HeapArray の長さが、何周も遅れて短くなる形（#2688、Cの問い3）。番号は定数5、長さは8で始まり、後から入る配列の長さが8（良）か2（悪）。
配列 D 本を1つずつ送る：裸の仮引数、積の欄、番号の変わる積。usage: lenshift35.py [-v] newlangc…"""
import sys,collections
from concurrent.futures import ThreadPoolExecutor
import run
def cases():
    for D in range(1,6):
        for how in('仮引数','積','積と数'):
            for ln,ok in(('usize(8)',1),('usize(7)',1),('usize(2)',0),('w9',1),('w2',0)):
                for at in('周の中','出口の後'):
                    R=range(D); num=', u: usize' if how=='積と数' else ''; S='struct T { '+', '.join(f'h{i}: HeapArray<u8>' for i in R)+num+' }\n' if how!='仮引数' else ''
                    rd=lambda b,z:f'let {z} = loan_read({b}) {{ |q| read(element(array_span(q), usize(5))) }}; '
                    fr=lambda p:''.join(f'release_heap({p}{i}); ' for i in R)
                    w='' if ln[0]!='w' else f'let wl = if (i == u8(6)) {{ usize({ {"w9":9,"w2":2}[ln]}) }} else {{ usize(8) }}; '; l='wl' if w else ln
                    if how=='仮引数':
                        L=f'loop (i = u8(0)'+''.join(f', b{i} = a{i}' for i in R)+f') {{ {rd("b0","v") if at=="周の中" else ""}{w}if (i < u8(9)) {{ match try_heap_array<u8>({l}) {{ None => {{ BRK }}, Some(h) => {{ release_heap(b0); continue(i + u8(1)'+''.join(f', b{i+1}' for i in range(D-1))+', h); }, } } else { BRK } }'
                        brk=('' if at=='周の中' else rd('b0','v'))+fr('b')+'break v;'; pre=''; post='r'
                        t=f'let r = {L.replace("BRK",brk)}; r'
                    else:
                        tk=lambda o,p:'let T { '+', '.join(f'h{i}: {p}{i}' for i in R)+(', u: '+p+'u' if num else '')+f' }} = {o}; '; mk=lambda V,u:'T { '+', '.join(f'h{i}: {v}' for i,v in enumerate(V))+(f', u: {u}' if num else '')+' }'
                        L=f'loop (t = {mk([f"a{i}" for i in R],"usize(0)")}, i = u8(0)) {{ {tk("t","b")}{rd("b0","v") if at=="周の中" else ""}{w}if (i < u8(9)) {{ match try_heap_array<u8>({l}) {{ None => {{ break {mk([f"b{i}" for i in R],"usize(1)")}; }}, Some(h) => {{ release_heap(b0); continue({mk([f"b{i+1}" for i in range(D-1)]+["h"],"usize(i)")}, i + u8(1)); }}, }} }} else {{ break {mk([f"b{i}" for i in R],"usize(1)")}; }} }}'
                        t=f'let r = {L}; {tk("r","c")}'+(rd('c0','v') if at!='周の中' else 'let v = u8(0); ')+fr('c')+'v'
                    for i in reversed(R): t=f'match try_heap_array<u8>(usize(8)) {{ None => {{ {"".join(f"release_heap(a{j}); " for j in range(i))}u8(0) }}, Some(a{i}) => {{ {t} }}, }}'
                    yield (how,D,ln,at),ok,S+f'export(c) fn go(c: bool, d: bool) -> u8 {{ {t} }}\nfn main() -> unit {{ unit }}\n'
if __name__=='__main__':
    V='-v' in sys.argv; C=list(cases())
    for k in [a for a in sys.argv[1:] if a!='-v']:
        with ThreadPoolExecutor(4) as e: R=list(e.map(lambda x:run.run(k,x[2]),C))
        n=collections.Counter(); w=collections.Counter(); bad=0
        for (nm,ok,t),(q,l,g,r) in zip(C,R):
            n[('良' if ok else '悪')+('受理' if q==0 else '断る')]+=1; f=(not ok and q==0) or r not in('','動いた') or (q==0)!=(l==0); bad+=f
            if f and bad<9: print('!!!',nm,ok,q,l,g,r[:60].replace('\n',' '))
            if q: w[('良 ' if ok else '悪 ')+nm[0]+' '+nm[2]+' '+g]+=1
        print(k,len(C),dict(n),'疑い',bad); [print('   ',a,b) for a,b in sorted(w.items()) if V or a[0]=='良']
