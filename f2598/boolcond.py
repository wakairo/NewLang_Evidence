"""条件を bool に入れてから使う形（#2590 の L05、第20回）。候補を見る前に固定した。
python3 boolcond.py newlangc [-t]
良：確かめた値と使う値が同じ。直に書く形（直）と、bool に入れる形（入）を対にする。悪：間に、添字、対象、長さ、bool の側が変わる。悪は必ず断る"""
import sys,re,subprocess,tempfile,collections
from concurrent.futures import ThreadPoolExecutor
H='s: span<read,u8>, t: span<read,u8>, p: ref<write,usize>, b: ref<write,bool>, i: usize, j: usize, n: usize, c: bool'
R=lambda e,x='s':f'let v = read(element({x}, {e})); usize(v)'
def IF(k,x,e='usize(0)'): return f'if ({k}) {{ {x} }} else {{ {e} }}'
G=[ # 名前, 直, 入
('範囲','' ,'i < len(s)',R('i')),('範囲と割り算','','i < len(s) && usize(0) < n',R('i')+' / n'),
('引き算','','i <= j','j - i'),('割り算','','n != usize(0)','i / n'),('2つの範囲','','i < len(s) && i < len(t)',R('i','t')),
('読んだ値','let k = read(p); ','k < len(s)',R('k')),('足した値','let k = i / usize(2); ','k < len(s)',R('k'))]
good=[]
for n,pre,k,x in G:
    good+=[(n,'直',pre+IF(k,x)),(n,'入',pre+f'let ok = {k}; '+IF('ok',x)),(n,'2回移す',pre+f'let ok = {k}; let o2 = ok; '+IF('o2',x)),(n,'否定',pre+f'let ok = {k}; '+f'if (!ok) {{ usize(0) }} else {{ {x} }}'),(n,'早く戻る',pre+f'let ok = {k}; if (!ok) {{ return usize(0); }} else {{ unit }}; {x}'),(n,'ほかの条件と',pre+f'let ok = {k}; '+IF('c && ok',x)),(n,'入れ子',pre+f'let ok = {k}; '+IF('c',IF('ok',x)))]
good+=[('直和',m,'let ok = i < len(s); let w = if (c) { Option<bool>::Some(ok) } else { Option<bool>::Some(%s) }; match w { None => { usize(0) }, Some(o2) => { '%y+IF('o2',R('i'))+' }, }') for m,y in [('入','c'),('定数','false')]]
RI=R('i'); K='let ok = i < len(s); '
bad=[
('別の添字',K+IF('ok',R('j'))),('別の対象',K+IF('ok',R('i','t'))),('1つ先',K+IF('ok','let q = i + usize(1); '+R('q'))),
('逆の腕',K+f'if (ok) {{ usize(0) }} else {{ {RI} }}'),('否定を忘れる',f'let ok = !{{ i < len(s) }}; '+IF('ok',RI)),
('境を含む','let ok = i <= len(s); '+IF('ok',RI)),('または',K+IF('ok || c',RI)),('またはを入れる','let ok = i < len(s) || c; '+IF('ok',RI)),
('短い範囲へ',K+'let u = subspan(s, usize(0), len(s) / usize(2)); '+IF('ok',R('i','u'))),
('後で読み直す','let k = read(p); let ok = k < len(s); store(p, j); let m = read(p); '+IF('ok',R('m'))),
('間で書かれた数','let ok = read(p) < len(s); store(p, j); '+IF('ok','let m = read(p); '+R('m'))),
('間で書かれた割る数','let ok = read(p) != usize(0); store(p, j); '+IF('ok','i / read(p)')),
('bool の方を書き替える',K+'store(b, ok); store(b, c); let o2 = read(b); '+IF('o2',RI)),
('bool の片腕だけ',K+'let o2 = if (c) { ok } else { true }; '+IF('o2',RI)),
('bool の片腕が別の添字',K+'let o2 = if (c) { ok } else { j < len(s) }; '+IF('o2',RI)),
('くり返しで古い bool','loop (k = usize(0), ok = usize(0) < len(s)) { if (k >= n) { break k; } else { unit }; let x = if (ok) { let v = read(element(s, k)); usize(v) } else { usize(0) }; continue(k + usize(1), ok); }'),
('くり返しで1つ前の bool','loop (k = usize(0), ok = usize(0) < len(s)) { if (!ok) { break k; } else { unit }; if (k >= n) { break k; } else { unit }; let v = read(element(s, k)); let o2 = k < len(s); continue(k + usize(1), o2); }'),
('くり返しで外の bool',K+'loop (k = i) { if (k >= n) { break k; } else { unit }; let x = if (ok) { let v = read(element(s, k)); usize(v) } else { usize(0) }; continue(k + usize(1)); }'),
('範囲を縮めるくり返し',K+'loop (u = s, k = usize(0)) { if (len(u) == usize(0) || k >= n) { break k; } else { unit }; let x = if (ok) { let v = read(element(u, i)); usize(v) } else { usize(0) }; let w = subspan(u, usize(1), len(u) - usize(1)); continue(w, k + usize(1)); }'),
('関数へ渡した bool','h(s, j, ok)'),('関数から返る bool','let ok = g(s, i); '+IF('ok',R('j'))),('関数の逆の bool','let ok = g2(s, i); '+IF('ok',RI)),
('structの欄の取り違え',K+'let w = W { a: c, b: ok }; let o2 = w@a; '+IF('o2',RI)),('structの数を替える',K+'let w = X { ok: ok, k: j }; let o2 = w@ok; let m = w@k; '+IF('o2',R('m'))),
('配列に入れた bool',K+'let w = Array<bool,2>{ok, c}; let o2 = loan_read(w) { |z| read(element(array_span(z), n % usize(2))) }; '+IF('o2',RI)),
*[('直和の中の bool '+n,K+a+'let w = if (c) { Option<bool>::Some(%s) } else { Option<bool>::Some(%s) }; match w { None => { usize(0) }, Some(o2) => { '%(x,y)+IF('o2',RI)+' }, }') for n,a,x,y in [('否定','','ok','!c'),('いつも真','','ok','true'),('逆の腕','','c','ok'),('別の添字','let k = j < len(s); ','ok','k'),('書ける所','let k = read(b); ','ok','k')]],
('長さの違う2つの範囲','let ok = len(s) <= len(t) && i < len(t); '+IF('ok',RI)),('引き算の向き','let ok = i <= j; '+IF('ok','i - j')),
]
bad=[(n,(K if 'ok' in t and 'let ok' not in t else '')+t) for n,t in bad]
D='''struct W { a: bool, b: bool }
struct X { ok: bool, k: usize }
fn h(s: span<read,u8>, i: usize, ok: bool) -> usize { if (ok) { let v = read(element(s, i)); usize(v) } else { usize(0) } }
'''
D2='''fn g(s: span<read,u8>, i: usize) -> bool { i < len(s) }
fn g2(s: span<read,u8>, i: usize) -> bool { i >= len(s) }
'''
def text(b): return (D if ' h(' in ' '+b or 'h(s' in b else D.split('fn h')[0])+D2+f'fn f({H}) -> usize {{ {b} }}\nfn main() -> unit {{ unit }}\n'
def run(k,t):
    with tempfile.NamedTemporaryFile('w',suffix='.nl') as f:
        f.write(t); f.flush(); q=subprocess.run([k,'--check',f.name],capture_output=True,text=True)
    if not q.returncode: return '受理'
    m=re.search(r'\((\w+)\)\[([\w-]+)\](.*)',q.stderr); return f'{m[1]} {m[2]}' if m else q.stderr[:90]
J=[('良',n,f,t) for n,f,t in good]+[('悪',n,'',t) for n,t in bad]
with ThreadPoolExecutor(4) as ex: Z=list(ex.map(lambda j:run(sys.argv[1],text(j[3])),J))
c=collections.Counter()
for (k,n,f,t),r in zip(J,Z):
    c[k,f,'受理' if r=='受理' else '断る']+=1
    if k=='悪' and r=='受理': print('!!! 誤受理',n)
    if '-t' in sys.argv or 'syntax' in r or 'semantic' in r: print(k,n,f,r)
print(len(J),'本、誤受理',c['悪','','受理'],dict(c))
