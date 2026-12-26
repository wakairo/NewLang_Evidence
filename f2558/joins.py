# 書いてから返す形の合流（#2555）。候補を見る前に作った表。同じ仕事を6つの書き方で書き、書いた後の値を信じてよいかを問う。
#   python3 joins.py [-v] [--run] newlangc…
# 場所の中身は、はじめ1。腕Aと腕Bが、それぞれ 書かない（-）／5を書く／0を書く。返った後に、10をその中身で割る。
# 0になり得る（どちらかの腕が0を書く）時は bad、なり得ない時は ok。返した値から腕が分かる時（known）は、その腕だけで決まる。
import sys,re,subprocess,tempfile,itertools,collections
from concurrent.futures import ThreadPoolExecutor
D='''sum Got { Hit(u8), Miss, }
struct Two { l: u8, r: u8 }
struct Box { d: HeapArray<u8>, n: u8 }
sum Own { Have(HeapArray<u8>), Gone(u8), }
'''
RET={'u8':('u8','u8(3)','u8(4)','let q=r;'),'unit':('unit','unit','unit',''),'option':('Option<u8>','Option<u8>::Some(u8(3))','Option<u8>::None',''),'sum':('Got','Got::Hit(u8(3))','Got::Miss',''),'bool':('bool','true','false','')}
DST={ # 仮引数、書く文、呼ぶ側の用意、貸して呼ぶ、読む、片付け
'ref':('d: ref<write,u8>','store(d,u8(%s));','let x=u8(1);','loan_write(x){|w| %s}','x',''),
'field':('d: ref<write,Two>','store(d@l,u8(%s));','let x=Two{l:u8(1),r:u8(1)};','loan_write(x){|w| %s}','x@l',''),
'other-field':('d: ref<write,Two>','store(d@r,u8(%s));','let x=Two{l:u8(1),r:u8(1)};','loan_write(x){|w| %s}','x@l',''),
'payload':('d: ref<write,Option<u8>>','match d { None => { unit }, Some(v) => { store(v,u8(%s)); unit }, };','let x=Option<u8>::Some(u8(1));','loan_write(x){|w| %s}','match x { None => { u8(1) }, Some(k) => { k }, }',''),
'whole-sum':('d: ref<write,Option<u8>>','store(d,Option<u8>::Some(u8(%s)));','let x=Option<u8>::Some(u8(1));','loan_write(x){|w| %s}','match x { None => { u8(1) }, Some(k) => { k }, }','')}
def w(dst,v): return '' if v=='-' else DST[dst][1]%v
FORM={
'if-tail':lambda a,b,ra,rb,R:f'if (c) {{ {a} {ra} }} else {{ {b} {rb} }}',
'if-return':lambda a,b,ra,rb,R:f'if (c) {{ {a} return {ra}; }} else {{ unit }}; {b} {rb}',
'loop-return':lambda a,b,ra,rb,R:f'loop (i=usize(0)) {{ if (i < n) {{ if (c) {{ {a} return {ra}; }} else {{ unit }}; continue(i + usize(1)); }} else {{ {b} return {rb}; }} }}',
'loop-break':lambda a,b,ra,rb,R:f'loop (i=usize(0)) {{ if (i < n) {{ if (c) {{ {a} break {ra}; }} else {{ unit }}; continue(i + usize(1)); }} else {{ {b} break {rb}; }} }}',
'flag':lambda a,b,ra,rb,R:f'let hit=loop (i=usize(0)) {{ if (i < n) {{ if (c) {{ break true; }} else {{ unit }}; continue(i + usize(1)); }} else {{ break false; }} }}; if (hit) {{ {a} {ra} }} else {{ {b} {rb} }}',
'extracted':None}
S={}
def body(form,dst,ra_w,rb_w,ret):
    R,ra,rb,_=RET[ret]; a,b=w(dst,ra_w),w(dst,rb_w); p=DST[dst][0]
    if form=='extracted': return f'fn hit({p})->{R} {{ {a} {ra} }}\nfn miss({p})->{R} {{ {b} {rb} }}\nfn f({p}, c: bool, n: usize)->{R} {{ loop (i=usize(0)) {{ if (i < n) {{ if (c) {{ return hit(d); }} else {{ unit }}; continue(i + usize(1)); }} else {{ return miss(d); }} }} }}\n'
    return f'fn f({p}, c: bool, n: usize)->{R} {{ {FORM[form](a,b,ra,rb,R)} }}\n'
for form,dst,(x,y),ret in itertools.product(FORM,DST,itertools.product('-50',repeat=2),RET):
    _,_,pre,call,rd,_=DST[dst]; bad='0' in x+y and dst!='other-field'; cons=lambda c:f'{pre} let r={call%f"f(w,{c},usize(2))"};'
    use=f'let k={rd}; let z=u8(10) / k;' 
    # 呼ぶ側も c を知らない
    S[f'{form}/{dst}/{x}{y}/{ret}/{"bad" if bad else "ok"}']=D+body(form,dst,x,y,ret)+f'fn go(c: bool)->u8 {{ {cons("c")} {use} z }}\nfn main()->unit {{ let p=go(true); let q=go(false); unit }}\n'
# HeapArray の要素へ書いて返す（要素の値の事実は残らないので、長さと解放を問う）、持ち主を直和で返す
for form,ret,(x,y) in itertools.product(FORM,RET,itertools.product('-5',repeat=2)):
    DST['heap']=('d: ref<write,HA>','{ let s=array_span(d@d); if (usize(1) < len(s)) { store(element(s,usize(1)),u8(%s)); unit } else { unit } };','','','','')
    f=body(form,'heap',x,y,ret).replace('HA','Box')
    for k,ix in(('ok','usize(1)'),('bad','usize(2)')):
        S[f'{form}/heap/{x}{y}/{ret}/{k}']=D+f+f'fn go(c: bool)->u8 {{ match try_heap_array<u8>(usize(2)) {{ None => {{ u8(1) }}, Some(h) => {{ let b=Box{{d:h,n:u8(1)}}; let r=loan_write(b){{|w| f(w,c,usize(2))}}; let v=loan_read(b){{|w| let s=array_span(w@d); read(element(s,{ix}))}}; let Box{{d,n}}=b; release_heap(d); v }}, }} }}\nfn main()->unit {{ let p=go(true); let q=go(false); unit }}\n'
def run(k,t,go):
    with tempfile.TemporaryDirectory() as d:
        open(d+'/i.nl','w').write(t); f=lambda *a:subprocess.run(a,cwd=d,capture_output=True,text=True); q=f(k,'--check','i.nl')
        if q.returncode: m=re.search(r'\[([\w-]+)\]',q.stderr); return m[1] if m else 'CRASH'
        if not go: return 'OK'
        if f(k,'--emit-c17-to','o.c','i.nl').returncode: return 'OK Cにならない'
        q=f('gcc-14','-std=c17','-O1','-w','-fsanitize=address,undefined','-fno-sanitize-recover=all','o.c','-o','o')
        if q.returncode: return 'OK CCFAIL'
        q=f('./o'); return 'OK' if not q.returncode and not q.stderr else 'OK 壊れた '+q.stderr[:80]
if __name__=='__main__':
    V='-v' in sys.argv; GO='--run' in sys.argv
    for k in [a for a in sys.argv[1:] if a[0]!='-']:
        c=collections.Counter(); w1=collections.Counter(); T={}
        with ThreadPoolExecutor(4) as ex: R=list(ex.map(lambda x:run(k,x,GO),S.values()))
        for n,r in zip(S,R):
            g=n.split('/')[-1]; ok=r[:2]=='OK'; c[g,'受理' if ok else '拒否']+=1; w1[g,n.split('/')[0],n.split('/')[1],r]+=1; T.setdefault(n.split('/',1)[1],set()).add(ok)
            if V or g=='bad' and ok or r[2:] and ok: print('!!!' if ok and (g=='bad' or r[2:]) else ' x ' if g=='ok' and not ok else '   ',n,r)
        print(k,len(S),dict(c),'書き方で判定が割れる組',sum(len(v)>1 for v in T.values()),'/',len(T)); [print('  ',*x,y) for x,y in sorted(w1.items(),key=lambda z:-z[1]) if x[0]=='ok' and x[3]!='OK'][:0]
        for x,y in sorted(w1.items(),key=lambda z:-z[1]):
            if x[0]=='ok' and x[3]!='OK': print('  ',*x,y)
