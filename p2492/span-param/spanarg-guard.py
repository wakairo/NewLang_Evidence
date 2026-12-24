# span の引数の対。FORM=now：今の仕様で書ける最も近い形（配列の ref を受け、本体の先頭で array_span）。FORM=new：span の引数（候補が出たら使う）。
# 使い方: FORM=now COMPILER=/tmp/bn/newlangc python3 spanarg.py
import os,re,sys; from lib import *
GUARD=os.environ.get('GUARD');FORM=os.environ.get('FORM','now'); NC=os.environ.get('COMPILER',F)
XS="let xs = Array<u8,4>{u8(1), u8(2), u8(3), u8(4)}; let g = loan_read(xs) { |x| read(element(array_span(x), %s)) };"
def fn(n,ps,ret,body):
    """ps: 'a:w:usize' は span<write,usize>、'e:=ref<...>' はそのまま"""
    out=[];pre=''
    for p in ps.split(', '):
        if ':=' in p: k,t=p.split(':=',1); out.append(f'{k}: {t}'); continue
        k,m,t=p.split(':'); m={'w':'write','r':'read'}[m]
        if FORM=='new': out.append(f'{k}: span<{m},{t}>'); pre+=f'let n_{k} = len({k}); assert(usize(3) < n_{k}); ' if GUARD else ''
        else: out.append(f'{k}0: ref<{m},Array<{t},4>>'); pre+=f'let {k} = array_span({k}0); '
    return f"fn {n}({', '.join(out)}) -> {ret} {{ {pre}{body} }}\n"
SP=(lambda r:f'array_span({r})') if FORM=='new' else (lambda r:r)
A4="let a = Array<usize,4>{usize(1), usize(2), usize(3), usize(0)};\n"
PT="struct P { i: usize, n: usize }\n"; AP="let a = Array<P,4>{P { i: usize(1), n: usize(1) }, P { i: usize(1), n: usize(1) }, P { i: usize(1), n: usize(1) }, P { i: usize(1), n: usize(1) }};\n"
main=lambda b:"fn main() -> unit {\n"+b+"\nunit }\n"
both=lambda f:A4+f"let v = loan_write(a) {{ |r| {f}({SP('r')}, {SP('r')}) }};\n"
Z='usize(0)'; e=lambda s,i=Z:f'element({s}, {i})'
RE=lambda mid,use:f"let k = read({e('p')}); assert(k < usize(4)); {mid} {XS%use} g"
C={}
def pair(n,ok,bad): C[n+'/ok'],C[n+'/bad']=ok,bad
W9=f"store({e('q')}, usize(99));"
# 1 重なる write 2本。確かめて束縛した値は使えるが、読み直した値は使えない
pair('ww',*[fn('f','p:w:usize, q:w:usize','u8',RE(W9,u))+main(both('f')) for u in('k',f"read({e('p')})")])
# 2 read の範囲から見ても、値は変わりうる
pair('rw',*[fn('f','p:r:usize, q:w:usize','u8',RE(W9,u))+main(both('f')) for u in('k',f"read({e('p')})")])
# 3 要素の ref と範囲
def ew(u): return fn('f','p:=ref<read,usize>, q:w:usize','u8',f"let k = read(p); assert(k < usize(4)); {W9} {XS%u} g")+main(A4+f"let v = loan_write(a) {{ |r| f(element(array_span(r), usize(0)), {SP('r')}) }};")
pair('elem-ref',ew('k'),ew('read(p)'))
def ew2(u): return fn('f','p:=ref<write,usize>, q:r:usize','u8',f"let k = read({e('q')}); assert(k < usize(4)); store(p, usize(99)); {XS%u} g")+main(A4+f"let v = loan_write(a) {{ |r| f(element(array_span(r), usize(0)), {SP('r')}) }};")
pair('elem-write',ew2('k'),ew2(f"read({e('q')})"))
# 4 配列全体の ref と範囲
def aw(u): return fn('f','p:=ref<write,Array<usize,4>>, q:r:usize','u8',f"let k = read({e('q')}); assert(k < usize(4)); store(p, Array<usize,4>{{usize(9), usize(9), usize(9), usize(9)}}); {XS%u} g")+main(A4+f"let v = loan_write(a) {{ |r| f(r, {SP('r')}) }};")
pair('whole-array',aw('k'),aw(f"read({e('q')})"))
# 5 積の要素：fieldの ref と、要素ごとの置き換え
def pw(u): return PT+fn('f','p:=ref<read,usize>, q:w:P','u8',f"let k = read(p); assert(k < usize(4)); store({e('q')}, P {{ i: usize(99), n: usize(99) }}); {XS%u} g")+main(AP+f"let v = loan_write(a) {{ |r| let s = array_span(r); let t = element(s, usize(0)); f(t@i, {SP('r')}) }};")
pair('field-ref',pw('k'),pw('read(p)'))
# 6 部分の範囲がずれて重なる（qの0番はpの1番）
def sw(u): return fn('f','p:w:usize','u8',f"let q = subspan(p, usize(1), usize(2)); let k = read({e('p','usize(1)')}); assert(k < usize(4)); {W9} {XS%u} g")+main(A4+f"let v = loan_write(a) {{ |r| f({SP('r')}) }};")
pair('subspan',sw('k'),sw(f"read({e('p','usize(1)')})"))
# 7 呼んだ後：呼ぶ側の別の範囲・配列そのものから見た値
def cs(u,h=W9): return fn('h','q:w:usize','unit',h+' unit')+main(A4+f"let v = loan_write(a) {{ |r| let s = array_span(r); let k = read(element(s, usize(0))); assert(k < usize(4)); h({SP('r')}); {XS%u} g }};")
pair('after-call',cs('k'),cs("read(element(s, usize(0)))"))
def cs2(u): return fn('h','q:w:usize','unit',W9+' unit')+main(A4+f"let k = loan_read(a) {{ |r| read(element(array_span(r), usize(0))) }}; assert(k < usize(4)); loan_write(a) {{ |r| h({SP('r')}) }}; let j = {u}; {XS%'j'}")
pair('after-loan',cs2('k'),cs2("loan_read(a) { |r| read(element(array_span(r), usize(0))) }"))
# 8 2段の呼出し、片方の道だけの書込み
def dd(u,b=W9): return fn('h','q:w:usize, on:=bool','unit',f"if (on) {{ {b} unit }} else {{ unit }}")+fn('g1','q:w:usize, on:=bool','unit',f"h({'q' if FORM=='new' else 'q0'}, on)")+main("let c = match try_allocate_one<u8>() { None => { false }, Some(b) => { let OneBacking { allocation, raw } = b; deallocate(allocation, raw); true }, };\n"+A4+f"let v = loan_write(a) {{ |r| let s = array_span(r); let k = read(element(s, usize(0))); assert(k < usize(4)); g1({SP('r')}, c); {XS%u} g }};")
pair('two-level',dd('k'),dd("read(element(s, usize(0)))"))
# 9 添字の分からない書込み
def ui(u): return fn('f','p:r:usize, q:w:usize, i:=usize','u8',f"let k = read({e('p')}); assert(k < usize(4)); if (i < len(q)) {{ store({e('q','i')}, usize(99)); unit }} else {{ unit }}; {XS%u} g")+main(A4+f"let v = loan_write(a) {{ |r| f({SP('r')}, {SP('r')}, usize(0)) }};")
pair('unknown-index',ui('k'),ui(f"read({e('p')})"))
# 10 swap で要素を入れ替える
AS="let a = Array<usize,4>{usize(1), usize(99), usize(3), usize(0)};\n"
def sp(u): return fn('f','p:w:usize, q:w:usize','u8',f"let k = read({e('p')}); assert(k < usize(4)); swap({e('p')}, {e('q','usize(1)')}); {XS%u} g")+main(AS+f"let v = loan_write(a) {{ |r| f({SP('r')}, {SP('r')}) }};")
pair('swap',sp('k'),sp(f"read({e('p')})"))
# 11 呼んだ関数の中で確かめた添字を、書き換えた後に使う（比較の事実だけ。数字の範囲には出ない）
def rl(u): return fn('f','p:r:usize, q:w:usize, m:=usize','usize',f"let k = read({e('p')}); assert(k <= m); {W9} m - {u}" if u=='k' else f"let k = read({e('p')}); assert(k <= m); {W9} let j = {u}; m - j")+main(A4+f"let v = loan_write(a) {{ |r| f({SP('r')}, {SP('r')}, usize(5)) }};")
pair('relation',rl('k'),rl(f"read({e('p')})"))
# 12 loop の中で毎回書く
def lp(u): return fn('f','p:r:usize, q:w:usize','u8',f"let k = read({e('p')}); assert(k < usize(4)); loop (i = usize(0)) {{ if (i < usize(2)) {{ {XS%u} {W9} continue(i + usize(1)); }} else {{ return u8(0); }} }}")+main(both('f'))
pair('loop',lp('k'),lp(f"read({e('p')})"))
# 13 入れ子の配列：内側の行の範囲と、行ごとの置き換え
def ne(u):
    T='Array<usize,4>'; r9='Array<usize,4>{usize(9), usize(9), usize(9), usize(9)}'
    return fn('f',f'p:r:usize, q:w:{T}','u8',f"let k = read({e('p')}); assert(k < usize(4)); store({e('q')}, {r9}); {XS%u} g")+main(f"let a = Array<{T},4>{{"+', '.join(['Array<usize,4>{usize(1), usize(1), usize(1), usize(1)}']*4)+f"}};\nlet v = loan_write(a) {{ |r| let s = array_span(r); let t = element(s, usize(0)); f({SP('t')}, {SP('r')}) }};")
pair('nested-row',ne('k'),ne(f"read({e('p')})"))
# 14 値の観測：重なる書込みが、生成したCでも見えること（noalias を付けていないか）
OBS=lambda n:fn('f','p:w:usize, q:w:usize','usize',f"store({e('p')}, usize(1)); store({e('q')}, usize(2)); read({e('p')})")+main(both('f')+f"assert(v == usize({n}));")
C['observe/ok']=OBS(2); C['observe/stop']=OBS(1)
if __name__=='__main__':
    for n,s in C.items():
        if len(sys.argv)>1 and not re.search(sys.argv[1],n): continue
        p='/home/user/w/f/r/sa.nl'; open(p,'w').write(s); r=run([NC,'--check',p]); o='CHECK OK' if not r.returncode else diag(r); x=''
        if not r.returncode:
            g='/home/user/w/f/r/sa.c'; q=run([NC,'--emit-c17-to',g,p]); x='emit '+diag(q)[:90] if q.returncode else ''
            if not q.returncode:
                c=run(['gcc-14','-std=c17','-O2','-fsanitize=address,undefined','-fno-sanitize-recover=all',g,'-o','/home/user/w/f/r/sa']); q=run(['/home/user/w/f/r/sa']) if not c.returncode else c; x='native '+(('exit %d '%q.returncode)+q.stderr[:70].strip() if q.returncode else 'ok')+(' RESTRICT' if 'restrict' in open(g).read() else '')
        print(n,'|',o,'|',x,flush=True)
