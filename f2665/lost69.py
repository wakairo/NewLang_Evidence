"""PR 2669 で、今のmainなら通るのに断る形（1人の所有者だけ）。python3 lost69.py 基準 候補"""
import sys,run
from chosen import OWN,COMMON
from told33 import idx,two
from lift33 import WR,OP,BK
from parts69 import W,SL,CM,PS,A,SA,T
L=[]
def o(n,body,more=''): L.append((n,OWN+COMMON+more+f'export(c) fn go(c: bool, d: bool) -> u8 {{ {two(body)} }}\nfn main() -> unit {{ unit }}\n'))
E='let q9 = shut(b); '; S='Cabinet::Sealed('+BK+')'
for t,mk,sh in (('Claim',BK,'shut(k)'),('Cabinet',S,'close(k)')):
    raw='a' if t=='Claim' else 'Cabinet::Sealed(a)'
    for n,x,y in (('両方で変える',W('u8(1)')+mk,W('u8(3)')+mk),('両方で同じに変える',W('u8(1)')+mk,W('u8(1)')+mk),('片方だけ変える',W('u8(1)')+mk,raw),('両方そのまま',raw,raw),('両方で読む',OP('a')+'let v = loan_read(rule) { |s| let r = ref_from_ptr(read, root, s); read(r@seal) }; '+mk,raw)):
        o(f'{t} {n}',E+f'let k = if (c) {{ {x} }} else {{ {y} }}; let o = {sh}; '+idx('o'))
        o(f'{t} {n} 添字に使わない',E+f'let k = if (c) {{ {x} }} else {{ {y} }}; {sh}')
        for cn in('c','true'): o(f'{t} {n} 関数 {cn}',E+f'let k = mk(a, {cn}); {sh}',f'fn mk(a: Claim, c: bool) -> {t} {{ if (c) {{ {x} }} else {{ {y} }} }}\n')
MB=lambda body,call,pre='':f'let k = mk({call}); let j = shut(b); close(k)'
for cn in('c','true'):
    for n,sig,body,call in (('部品3つ',PS,f'if (p) {{ {SA} }} else {{ let x = shut({A}); Cabinet::Vacant }}','ar, ao, ad, '),
      ('部品3つ 先に組む',PS,f'let z = {A}; if (p) {{ Cabinet::Sealed(z) }} else {{ let x = shut(z); Cabinet::Vacant }}','ar, ao, ad, '),
      ('部品3つ 両方で渡す',PS,f'if (p) {{ {SA} }} else {{ {SA} }}','ar, ao, ad, '),
      ('部品3つ 先に読む',PS,f'let v = loan_read(l) {{ |s| let q = ref_from_ptr(read, r, s); read(q@seal) }}; if (p) {{ {SA} }} else {{ let x = shut({A}); Cabinet::Vacant }}','ar, ao, ad, '),
      ('Claim を開いて組み直す','z: Claim, p: bool',f'let Claim {{ root: r, room: m, rule: l }} = z; if (p) {{ {SA} }} else {{ let x = shut({A}); Cabinet::Vacant }}','Claim { root: ar, room: ao, rule: ad }, '),
      ('部品3つ 早い return',PS,f'if (p) {{ return {SA}; }} else {{ unit }}; let x = shut({A}); Cabinet::Vacant','ar, ao, ad, ')):
        o(f'{n} {cn}','let Claim { root: ar, room: ao, rule: ad } = a; '+f'let k = mk({call}{cn}); let j = shut(b); close(k)',f'fn mk({sig}) -> Cabinet {{ {body} }}\n')
if __name__=='__main__':
    for n,t in L:
        a,b=[run.run(k,t) for k in sys.argv[1:3]]
        print('!!! 失う' if a[0]==0 and a[1]==0 and (b[0] or b[1]) else '得る  ' if b[0]==0 and a[0] else '同じ  ',n,a[:3],b[:3],b[3])
