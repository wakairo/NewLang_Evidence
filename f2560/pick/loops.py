"""くり返しの中で選ぶ形、`unchecked` の参照との組、`!!` で選ぶ形。python3 loops.py newlangc [--write]
印：良い（断っても誤受理ではないが、書けるはず）、悪い（受理したら誤受理）、約束が真（unchecked の約束を守っている）、見る（動かして決める）"""
import sys,os,collections,itertools
from concurrent.futures import ThreadPoolExecutor
from pick import *
E2='fn end(o: Own) -> unit { '+end('o',5)+'unit }\n'
MK=f'fn mk(g: OneBacking, v: u8) -> Own {{ let OneBacking {{ allocation, raw }} = g; let e = into_slot<Node>(raw); let d = lifetime_domain(); let p = loan_read(d) {{ |s| initialize(e, Node {{ next: {O}::None, v: v }}, s) }}; Own {{ p: p, a: allocation, d: d }} }}\n'
HD=PICK+E2+MK
m=lambda i:''.join(make(i,i*20+1))
m1,o1=make(1,1); m2,o2=make(2,200); m3,o3=make(3,77)
op='let Own { p: p5, a: a5, d: d5 } = o; '
back='let {n} = Own {{ p: p5, a: a5, d: d5 }}; '
one=lambda t,none:'match try_allocate_one<Node>() { None => { '+none+' }, Some(g) => { '+t+' }, }'
R=[]; add=lambda n,ok,t:R.append((n,ok,t))
# (1) 1回ごとに2つ確保し、つないで、選んで、使って、終える
INL='let o = if (c) { '+end('y',3)+'x } else { '+end('x',4)+'y }; '; CALL='let o = pick(x, y, c); '
USE={'自分を読む':(rd('p5','d5'),0),'nextの先を読む':(rd('p5','d5','next','q')+'match q { None => { unit }, Some(t) => { '+rd('t','d5')+'unit }, }; ',1),'古いp1を読む':(rd('p1','d5'),1),'古いp2を読む':(rd('p2','d5'),1),'unchecked、条件に合う古い方を読む':('if (c) { '+rd('p1','d5').replace('ref_from','unchecked ref_from')+'unit } else { '+rd('p2','d5').replace('ref_from','unchecked ref_from')+'unit }; ',2),
 'unchecked の後に確かめた参照':('if (c) { '+rd('p1','d5').replace('ref_from','unchecked ref_from')+'unit } else { '+rd('p2','d5').replace('ref_from','unchecked ref_from')+'unit }; '+rd('p1','d5'),1),
 'uncheckedの後にnextの先':('let k = loan_read(d5) { |s| let u = unchecked ref_from_ptr(read, p5, s); read(u@v) }; '+rd('p5','d5','next','q')+'match q { None => { unit }, Some(t) => { '+rd('t','d5')+'unit }, }; ',1),
 'uncheckedのrefを持ったまま終える':('let k = loan_read(d5) { |s| let u = unchecked ref_from_ptr(read, p5, s); end(Own { p: p5, a: a5, d: d5 }); read(u@v) }; ',3),
 'uncheckedの約束が真、先を読む':('let k = loan_read(d5) { |s| let u = unchecked ref_from_ptr(read, p5, s); let w = ref_from_ptr(read, p5, s); if (read(u@v) == read(w@v)) { u8(1) } else { u8(2) } }; ',2)}
LS={'互い':((1,2),(2,1)),'xがyを':((1,2),),'無し':()}
for (ln,ls),(pn,pk),(un,(u,t)),w in itertools.product(LS.items(),{'その場':INL,'関数':CALL}.items(),USE.items(),('外','中')):
    # 選ばれた方の番号が分からないので、古いポインタの使用は悪い。無しの時の next の先は、来ない腕
    ok='約束が真' if t==2 else '悪い' if t else '良い'
    if t==1 and 'next' in un and not ls: ok='良い'
    body=m1+m2+''.join(link(i,j,f'd{i}') for i,j in ls)+o1+o2+pk+op+u+(fin(5) if t!=3 else '')
    if w=='外': add(f'1回/{ln}/{pn}/{un}',ok,prog(2,body+'n',HD))
    else:
        src=H+HD+f'fn once(c: bool, n: u8) -> u8 {{ {alloc(2,body+"n")} }}\nfn go(c: bool, e: bool, n: u8) -> u8 {{ loop (i = u8(0)) {{ if (i < u8(3)) {{ let q = once(c, i); continue(i + u8(1)); }} else {{ break n; }} }} }}\nfn main() -> unit {{ let a = go(true, true, u8(3)); let b = go(false, false, u8(4)); unit }}\n'
        add(f'くり返しから呼ぶ/{ln}/{pn}/{un}',ok,src)
# (2) 持ち主をくり返しで運び、毎回あたらしい物と選ぶ
for cn,cond in {'c':'c','回で変わる':'i == u8(1)','中身で':'kv < u8(20)','!!c':'!!c'}.items():
  for ln in('つながない','新しい方が運ぶ方を指す','運ぶ方が新しい方を指す','両方'):
    for un in('使わない','nextの先を読む','前の回のポインタを読む','自分を読む','入る前のp1を読む'):
      for how in('関数','その場'):
        new=''.join(make(2,200))   # y
        pre='let Own { p: p7, a: a7, d: d7 } = o0; '+rd('p7','d7',v='kv')
        lk=(('let ob = '+f'loan_read(d2) {{ |s| let r = ref_from_ptr(write, p2, s); replace(r@next, {O}::Some(p7)) }}; ') if ln in('新しい方が運ぶ方を指す','両方') else '')+(f'let oc = loan_read(d7) {{ |s| let r = ref_from_ptr(write, p7, s); replace(r@next, {O}::Some(p2)) }}; ' if ln in('運ぶ方が新しい方を指す','両方') else '')
        mk2,oy=make(2,200)
        sel=f'let o = pick(x, y, {cond}); ' if how=='関数' else f'let o = if ({cond}) {{ '+end('y',3)+'x } else { '+end('x',4)+'y }; '
        u={'使わない':'','nextの先を読む':USE['nextの先を読む'][0],'前の回のポインタを読む':rd('pp','d5'),'自分を読む':rd('p5','d5'),'入る前のp1を読む':rd('p1','d5')}[un]
        bad=un in('前の回のポインタを読む','入る前のp1を読む') or un=='nextの先を読む' and ln!='つながない'
        it=pre+mk2.replace('g2','g')+lk+'let x = Own { p: p7, a: a7, d: d7 }; '+oy+sel+op+u+'let o9 = Own { p: p5, a: a5, d: d5 }; continue(i + u8(1), o9, p5);'
        lp=f'let r = loop (i = u8(0), o0 = x, pp = p1) {{ if (i < u8(3)) {{ match try_allocate_one<Node>() {{ None => {{ break o0; }}, Some(g) => {{ {it} }}, }} }} else {{ break o0; }} }}; end(r); n'
        add(f'運ぶ/{cn}/{ln}/{how}/{un}','見る' if bad else '良い',prog(1,m1+o1+lp,HD))
if __name__=='__main__':
    c=collections.Counter(); path=os.path.dirname(os.path.abspath(__file__))+'/loops.tsv'; w='--write' in sys.argv; old={} if w or not os.path.exists(path) else dict(l.rstrip('\n').rsplit('\t',1) for l in open(path)); out=[]
    with ThreadPoolExecutor(4) as ex:
        for name,ok,r in ex.map(lambda i:run(sys.argv[1],i),R):
            a=r.startswith('受理'); c[name.split('/')[0],ok,'受理' if a else r]+=1
            if '壊れる' in r or '通らない' in r or '異常' in r or(a and ok=='悪い'): c['!!!']+=1; print('!!!',name,ok,r,flush=True)
            if name in old and old[name].startswith('受理')!=a: print('違う',name,old[name],r)
            out.append(f'{name}\t{r}\n')
    if w: open(path,'w').writelines(out)
    for k,v in sorted(c.items(),key=str): print(v,k)
