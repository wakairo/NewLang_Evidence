# 答えの使い回しの反例の続き（#2585）。f2570/reuse.py の102組に足す。
#   python3 alias.py newlangc [--write]      正しい答えは alias.tsv（main 9f7aa67a）
# 同じ物を2つの引数に渡す呼出しと、`s[k]` へ書いた後に違う定数で呼ぶ形。定義は全部通り、呼び方だけで答えが変わる。
# 組み立て方（同じ関数、別の関数、2段）と7つの順番は reuse.py と同じ。「良」には、同じ物を渡しても正しい呼び方も入れる。
import sys,os
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H+'/../f2570')
from reuse import build,run,A8,IX
W='struct W { size: usize, other: usize }\n'
DIV=W+'fn h(p: ref<read,W>, q: ref<write,W>, v: usize) -> usize { if (usize(0) < read(p@size)) { store(q@size, v); let z = read(p@size); usize(9) / z } else { usize(0) } }'
RDDIV=W+'fn h(p: ref<write,W>, q: ref<write,W>, v: usize) -> usize { if (usize(0) < read(p@size)) { store(q@size, v); let z = read(p@size); usize(9) / z } else { usize(0) } }'
two='let a = W { size: usize(3), other: usize(3) }; let b = W { size: usize(3), other: usize(3) }; '
def lw(x,body): return f'loan_write({x[0]}) {{ |{x[1]}| {body} }}'
ab=lambda e:two+'let r = '+lw(('a','x'),lw(('b','y'),e))+';'
aa=lambda e:two+'let r = '+lw(('a','x'),e)+';'
RAW='struct Counter { amount: u32 }\n'
EL='fn h(t: ref<write,Array<usize,4>>, k: usize, m: usize) -> usize { let z = array_span(t); if (k < usize(4)) { if (m < usize(4)) { store(element(z, m), usize(3)); store(element(z, k), usize(9)); read(element(z, m)) } else { usize(1) } } else { usize(1) } }'
EW='fn h(t: ref<write,Array<usize,4>>, k: usize) -> unit { if (k < usize(4)) { store(element(array_span(t), k), usize(9)); unit } else { unit } }'
RW=RAW+'fn h(k: usize, m: usize) -> unit { if (k < usize(4)) { unit } else { return unit; }; match try_allocate_one<Counter>() { None => { unit }, Some(grant) => { let OneBacking { allocation, raw } = grant; loan_read(raw) { |s| storage_write_byte(s, k, byte(u8(7))); if (k == m) { let v = storage_read_byte(s, k); unit } else { unit } }; deallocate(allocation, raw); unit }, } }'
A4='let t = Array<usize,4>{usize(1), usize(1), usize(1), usize(1)}; '
sk=lambda k,m:A8+A4+f'let r = loan_write(t) {{ |z| h(z, usize({k}), usize({m})) }};'+IX
P3=W+'fn h(p: ref<write,W>, q: ref<write,W>, r: ref<write,W>) -> usize { store(p@size, usize(3)); store(q@size, usize(9)); store(r@size, usize(3)); read(p@size) }'
three='let a = W { size: usize(1), other: usize(1) }; let b = W { size: usize(1), other: usize(1) }; let c = W { size: usize(1), other: usize(1) }; '
def p3(e): return A8+three+'let r = '+lw(('a','x'),lw(('b','y'),lw(('c','w'),e)))+';'+IX
FLD=W+'fn h(a: ref<write,usize>, b: ref<write,usize>) -> usize { store(a, usize(3)); store(b, usize(9)); read(a) }'
fld=lambda e:A8+two+'let r = '+lw(('a','x'),lw(('b','y'),e))+';'+IX
OUT=W+'fn h(p: ref<write,W>, f: ref<write,usize>) -> usize { store(p@size, usize(3)); store(f, usize(9)); read(p@size) }'
WHOLE=W+'fn h(p: ref<write,W>, q: ref<write,W>) -> usize { store(p@size, usize(3)); store(q, W { size: usize(9), other: usize(9) }); read(p@size) }'
SWAP='fn h(a: ref<write,usize>, b: ref<write,usize>) -> usize { store(a, usize(3)); store(b, usize(9)); swap(a, b); read(b) }'
EXIT=W+'fn h(p: ref<write,W>, q: ref<write,W>, c: bool) -> usize { store(p@size, usize(3)); if (c) { store(q@size, usize(9)); return read(p@size); } else { unit }; store(q@size, usize(3)); read(p@size) }'
LOOPW=W+'fn h(p: ref<write,W>, q: ref<write,W>, n: usize) -> usize { store(p@size, usize(3)); loop (i = usize(0)) { if (i < usize(2)) { store(q@size, usize(9)); continue(i + usize(1)); } else { break unit; } }; read(p@size) }'
AFT=W+'fn h(p: ref<write,W>, q: ref<write,W>) -> unit { store(p@size, usize(3)); store(q@size, usize(9)); unit }'
ARR='fn h(t: ref<write,Array<usize,4>>, e: ref<write,usize>) -> usize { let s = array_span(t); store(element(s, usize(2)), usize(3)); store(e, usize(9)); read(element(s, usize(2))) }'
arr=lambda j:A8+A4+f'let u = Array<usize,4>{{usize(1), usize(1), usize(1), usize(1)}}; let r = loan_write(t) {{ |z| loan_write(u) {{ |y| h(z, element(array_span({j[0]}), usize({j[1]}))) }} }};'+IX
L=[
('書いて割る（注意の形）',DIV,ab('h(x, y, usize(0))'),aa('h(x, x, usize(0))')),
('書いて割る、同じ物でも値が0でなければ正しい',DIV,aa('h(x, x, usize(1))'),aa('h(x, x, usize(0))')),
('書いて割る、両方write',RDDIV,ab('h(x, y, usize(0))'),ab('h(y, y, usize(0))')),
('3つの引数の、どの2つが同じか',P3,p3('h(x, y, x)'),p3('h(x, x, y)')),
('3つとも同じなら正しい',P3,p3('h(x, x, x)'),p3('h(x, x, w)')),
('3つの引数、後ろの2つだけ同じなら正しい',P3,p3('h(x, y, y)'),p3('h(y, y, x)')),
('同じ物の、違う欄と同じ欄',FLD,fld('h(x@size, x@other)'),fld('h(x@size, x@size)')),
('違う物の、同じ名前の欄',FLD,fld('h(x@size, y@size)'),fld('h(y@size, y@size)')),
('全体と、その中の欄',OUT,fld('h(x, x@other)'),fld('h(x, x@size)')),
('全体を書く',WHOLE,fld('h(x, y)'),fld('h(x, x)')),
('入れ替える',SWAP,A8+'let a = usize(1); let b = usize(1); let r = '+lw(('a','x'),lw(('b','y'),'h(x, y)'))+';'+IX,A8+'let a = usize(1); let b = usize(1); let r = '+lw(('a','x'),lw(('b','y'),'h(x, x)'))+';'+IX),
('途中の出口だけで重なりが効く',EXIT,fld('h(x, y, m < usize(3))'),fld('h(x, x, m < usize(3))')),
('途中の出口だけで重なりが効く、定数の条件',EXIT,fld('h(x, y, true)'),fld('h(x, x, true)')),
('くり返しの中の書込み',LOOPW,fld('h(x, y, n)'),fld('h(x, x, n)')),
('戻り値でなく、書いた先に残る重なり',AFT,A8+two+lw(('a','x'),lw(('b','y'),'h(x, y)'))+'; let r = a@size;'+IX,A8+two+lw(('a','x'),lw(('b','y'),'h(x, x)'))+'; let r = a@size;'+IX),
('配列と、その要素',ARR,arr(('y',2)),arr(('z',2))),
('配列と、その違う要素',ARR,arr(('z',1)),arr(('z',2))),
('s[k] に書いて、違う定数で読む',EL,sk(0,1),sk(1,1)),
('s[k] に書いて、定数を入れ替える',EL,sk(3,2),sk(2,2)),
('s[k] に書いて、片方が分からない',EL,sk(0,1),A8+A4+'let r = loan_write(t) { |z| h(z, n, usize(1)) };'+IX),
('s[k] に書いた後、外で読む',EW,A8+A4+'loan_write(t) { |z| h(z, usize(0)) }; let r = loan_read(t) { |z| read(element(array_span(z), usize(1))) };'+IX,A8+A4+'loan_write(t) { |z| h(z, usize(1)) }; let r = loan_read(t) { |z| read(element(array_span(z), usize(1))) };'+IX),
('生のバイトの k に書いて、k と違う定数を渡す（正しいのに今は断る。受理に変わってもよい）',RW,'h(usize(1), usize(1));','h(usize(0), usize(1));'),
]
if __name__=='__main__':
    k=sys.argv[1]; path=H+'/alias.tsv'; w='--write' in sys.argv; old={} if w else dict(l.rstrip('\n').split('\t',1) for l in open(path)); out=[]; bad=0
    for n,D,g,b in L:
        for mode in('同じ関数','別の関数','2段'):
            r={q:run(k,build(D,[g if c=='良' else b for c in q],mode)) for q in('良','悪','良良','良悪','悪良','悪悪','良悪良')}; why=[]
            if any(r[q][0]!='受理' for q in('良','良良')): why.append(f"良が通らない {r['良']}/{r['良良']}")
            if r['悪'][0]=='受理': why.append('悪が通る（受理でよい）' if '受理に変わってもよい' in n else '悪が通る')
            why+=[f'{q}が違う {r[q]}' for q in('良悪','悪良','悪悪','良悪良') if r[q]!=r['悪']]
            key=f'{n}/{mode}'; val=r['悪'][0]
            if old and old.get(key)!=val: why.append(f'固定した答え {old.get(key)}')
            out.append(f'{key}\t{val}\n'); bad+=bool(why)
            if why: print('!!!',key,val,why)
    if w: open(path,'w').writelines(out)
    print(len(out),'組、食い違い',bad)
