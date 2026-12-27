# 診断のために条件を仮に置いて先へ進む方式（#2584 のア）で、仮が合否に漏れる故障の例。
#   python3 assume.py newlangc [--write]      正しい答えは assume.tsv（main 9f7aa67a）
# 良い版（確かめてから使う）は受理し、何も言わない。悪い版は、下の全部の入口で断り、Cを1バイトも出さず、前からあるファイルに触らない。
# 最初に出る診断の符号と行は、固定した答えと同じ。
import sys,os,re,subprocess,tempfile
from concurrent.futures import ThreadPoolExecutor
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
import alias
G='let g = Array<u8,8>{u8(0), u8(1), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0)}; '
El=lambda i:f'{G}let v = loan_read(g) {{ |z| read(element(array_span(z), {i})) }};'
If=lambda c,b:f'if ({c}) {{ {b} unit }} else {{ unit }};'
HEAP=lambda b:'match try_heap_array<u8>(usize(4)) { None => { unit }, Some(b) => { '+b+' }, };'
# 名前: (悪い文, 良い文)。n と m は usize の仮引数。上の5つは条件を仮に置ける物、下の4つは置けない物
F={
'要素':(El('n'),If('n < usize(8)',El('n'))),
'割り算':('let q = usize(9) / n;',If('usize(0) < n','let q = usize(9) / n;')),
'引き算':('let q = n - m;',If('m <= n','let q = n - m;')),
'足し算':('let q = n + usize(1);',If('n < usize(9)','let q = n + usize(1);')),
'範囲':(G+'let v = loan_read(g) { |z| len(subspan(array_span(z), usize(0), n)) };',If('n <= usize(8)',G+'let v = loan_read(g) { |z| len(subspan(array_span(z), usize(0), n)) };')),
'0で割る':('let q = usize(9) / usize(0);','let q = usize(9) / usize(1);'),
'片付け忘れ':(HEAP('unit'),HEAP('release_heap(b); unit')),
'2回片付ける':(HEAP('release_heap(b); release_heap(b); unit'),HEAP('release_heap(b); unit')),
'型の違い':('let q = n + u8(1);','let q = usize(1) + usize(1);'),
}
# 置く場所。@ が文、# が2つ目の文（無ければ空）。漏れ方ごとに、違う所で仮が捨てられる
T='fn t(n: usize, m: usize) -> unit { %s unit }\n'; M='fn main() -> unit { unit }\n'
C={
'並び':T%'@ #'+M,
'片方の腕':T%'if (m < usize(5)) { @ unit } else { unit }; #'+M,
'もう片方の腕':T%'if (m < usize(5)) { unit } else { @ unit }; #'+M,
'returnする腕':T%'if (m < usize(5)) { @ return unit; } else { unit }; #'+M,
'matchの腕':T%'let o = if (m < usize(5)) { Option<usize>::Some(m) } else { Option<usize>::None }; match o { None => { unit }, Some(w) => { @ unit }, }; #'+M,
'くり返しの中':T%'loop (i = usize(0)) { if (i < usize(3)) { @ continue(i + usize(1)); } else { break unit; } }; #'+M,
'くり返しの出口':T%'loop (i = usize(0)) { if (i < usize(3)) { continue(i + usize(1)); } else { @ break unit; } }; #'+M,
'くり返しの後':T%'loop (i = usize(0)) { if (i < usize(3)) { continue(i + usize(1)); } else { break unit; } }; @ #'+M,
'借用の中':T%'let c = u8(1); let k = loan_read(c) { |y| @ read(y) }; #'+M,
'持ち主がいる間':T%'match try_heap_array<u8>(usize(4)) { None => { unit }, Some(own) => { @ release_heap(own); unit }, }; #'+M,
'呼ぶ値では起きない':T%'@ #'+'fn main() -> unit { t(usize(4), usize(2)) }\n',
'呼ばれる側、2か所から':T%'@ #'+'fn u(n: usize, m: usize) -> unit { t(n, m); t(m, n); unit }\n'+M,
'前の関数':T%'@'+'fn u(n: usize, m: usize) -> unit { # unit }\n'+M,
'main の後ろの関数':M+T%'@ #',
'公開する関数':'export(c) '+T%'@ #'+M,
'公開する関数から呼ぶ':T%'@ #'+'export(c) fn u(n: usize, m: usize) -> unit { t(n, m) }\n'+M,
'main の中':'fn pick(a: usize) -> usize { a }\nfn main() -> unit { let n = pick(usize(9)); let m = pick(usize(9)); @ # unit }\n',
}
L=[]   # 名前, 本文, 'ok' か 'no'
for c,t in C.items():
    for f,(b,g) in F.items():
        if c=='main の中' and f in('割り算','引き算','足し算'): continue    # 9 では正しい
        L+=[(f'{c}/{f}/悪',t.replace('@',b).replace('#',''),'no'),(f'{c}/{f}/良',(t.replace('usize(9)','usize(3)') if c=='main の中' else t).replace('@',g).replace('#',''),'ok')]   # main の中の 9 では、確かめの腕が来ない
# 2つ目。仮が真だと来ない腕、仮と食い違う腕、同じ誤り、直した1つ目
IN={'要素':'n < usize(8)','割り算':'usize(0) < n','引き算':'m <= n','足し算':'n < usize(9)'}
for c in('並び','片方の腕','くり返しの中','前の関数','main の後ろの関数'):
    for f,q in IN.items():
        b,g=F[f]; j='要素' if f in('引き算','足し算') else '引き算'   # 1つ目の逆が成り立つ腕でも誤りのままの物
        two={'仮が真なら来ない腕':f'if ({q}) {{ unit }} else {{ {F[j][0]} unit }};','仮が真なら来ない腕の0割り':f'if ({q}) {{ unit }} else {{ {F["0で割る"][0]} unit }};','同じ誤り':b,'別の誤り':F[j][0],'置けない誤り':F['片付け忘れ'][0]}
        for k,x in two.items():
            for w,first in(('両方',b),('1つ目は直した',g)): L.append((f'{c}/{f}+{k}/{w}',C[c].replace('@',first).replace('#',x if ' q ' not in x and ' g ' not in x else x.replace('let q ','let q2 ').replace('let g ','let g2 ').replace('(g)','(g2)').replace('let v ','let v2 ')),'no'))
        L.append((f'{c}/{f}、仮と逆の腕の中',C[c].replace('@',f'if ({q}) {{ unit }} else {{ {b} let q0 = usize(9) / usize(0); unit }};').replace('#',''),'no'))
# 数。終了コードの下位8ビットが0になる数と、1つの関数で5件という上限の前後
for k in(2,4,5,6,7,20):
    L.append((f'数/1つの関数に{k}',T%' '.join(f'let q{i} = usize(9) / n; ' if i%2 else f'let q{i} = n - m; ' for i in range(k))+M,'no'))
for k in(5,6,128,255,256,257): L.append((f'数/{k}個の関数',''.join(f'fn t{i}(n: usize) -> usize {{ usize(9) / n }}\n' for i in range(k))+M,'no'))
# 定義は通り、呼び方だけが悪い物（線2の例と同じ関数）
for n,D,g,b in alias.L:
    if '受理に変わってもよい' in n: continue
    L+=[(f'呼び方/{n}/{x}',alias.build(D,[s],'同じ関数'),y) for x,s,y in(('良',g,'ok'),('悪',b,'no'))]
# 16本より多い道がある時だけ使う、呼出しごとの道の確かめ（SITE_CLOSED）。公開の約20,000本で、通るのは1本だけ
L+=[(f'道/{x}',open(f'{H}/path-{x}.nl').read(),y) for x,y in(('good','ok'),('bad','no'))]
def go(k,t):
    r=[]
    with tempfile.TemporaryDirectory() as d:
        open(d+'/i.nl','w').write(t); ex='export(c)' in t
        def one(*a):
            for f in('o.c','l.c','l.h'): open(d+'/'+f,'w').write('前からある\n')
            q=subprocess.run([k,*a,'i.nl'],cwd=d,capture_output=True,text=True); same=all(open(d+'/'+f).read()=='前からある\n' for f in('o.c','l.c','l.h'))
            return q,same,sorted(os.listdir(d))==['i.nl','l.c','l.h','o.c']
        q,s,l=one('--check'); m=re.search(r':(\d+):\d+-[\d:]+: \w+(?:\(\w+\))?\[([\w-]+)\]',q.stderr); first=f'{m[2]}@{m[1]}' if m else ''
        r.append(('check',q.returncode,s and l and not q.stdout,bool(q.stderr)))
        ways=[('c17',('--emit-c17-to','o.c')),('stdout',()),('assume',('--contracts=assume','--emit-c17-to','o.c')),('stdout-assume',('--contracts=assume',))]+([('library',('--emit-c-library','l')),('library-assume',('--contracts=assume','--emit-c-library','l'))] if ex else [])
        for n,a in ways: q,s,l=one(*a); r.append((n,q.returncode,s and l and not q.stdout,bool(q.stderr)))
    return first,r
if __name__=='__main__':
    k=sys.argv[1]; path=H+'/assume.tsv'; w='--write' in sys.argv; old={} if w else {x[0]:x[1:] for x in(l.rstrip('\n').split('\t') for l in open(path))}; out=[]; bad=0
    with ThreadPoolExecutor(4) as ex:
        for (n,t,want),(first,r) in zip(L,ex.map(lambda x:go(k,x[1]),L)):
            why=[]
            for e,rc,clean,said in r:
                if want=='no':
                    if rc==0: why.append(f'{e} が受理')
                    elif rc not in(3,): why.append(f'{e} の終了コード {rc}')
                    if not clean: why.append(f'{e} が何か書いた')
                elif e=='check' and (rc or said): why.append(f'良い版を断るか、何か言う {rc} {first}')
            codes=','.join(f'{e}:{rc}' for e,rc,_,_ in r)
            if old and old.get(n)!=[want,first,codes]: why.append(f'固定した答え {old.get(n)} 今 {first} {codes}')
            out.append(f'{n}\t{want}\t{first}\t{codes}\n'); bad+=bool(why)
            if why and os.environ.get('Q') is None: print('!!!',n,why)
    if w: open(path,'w').writelines(out)
    print(len(L),'本、食い違い',bad)
