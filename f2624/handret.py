"""受け取った持ち主を返す時の、手書きの悪い例。python3 handret.py newlangc…。悪 = 断るのが正しい"""
import sys,subprocess,tempfile
D='struct K { d: LifetimeDomain, n: usize }\n'; M='fn main() -> unit { unit }\n'; L='loop (i = usize(0)) { if (i < n) { continue(i + usize(1)); } else { %s } }'
f=lambda b,ps='d: LifetimeDomain',t='LifetimeDomain':D+f'fn f({ps}, n: usize) -> {t} {{ {L%b} }}\n'+M
A='h: HeapArray<usize>';H='HeapArray<usize>'
X={'良 返す':f('return d;'),'良 heap':f('return h;',A,H),
'悪 貸している間に返す':f('loan_read(d) { |s| return d; }'),'悪 貸している間に返す 書ける':f('loan_exclusive_read(d) { |s| return d; }'),
'悪 heap 貸している間':f('loan_read(h) { |s| return h; }',A,H),'悪 heap 書く貸し':f('loan_write(h) { |s| return h; }',A,H),
'悪 struct の欄を貸している間':f('loan_read(k@d) { |s| return k; }','k: K','K'),
'悪 終わらせて返す':f('finalize_domain(d); return d;'),'悪 heap 解放して返す':f('release_heap(h); return h;',A,H),
'悪 2つ受け取り1つを忘れる':f('return d;','d: LifetimeDomain, e: LifetimeDomain'),
'悪 作った物を忘れる':f('let m = lifetime_domain(); return d;'),'良 作った物を終わらせる':f('let m = lifetime_domain(); finalize_domain(m); return d;'),
'悪 別々の物':f('if (n > usize(3)) { return d; } else { return e; }','d: LifetimeDomain, e: LifetimeDomain'),
'悪 1つの道だけ終わらせる':f('if (n > usize(3)) { finalize_domain(d); return d; } else { return d; }'),
'悪 くり返しの中で終わらせる':D+'fn f(d: LifetimeDomain, n: usize) -> LifetimeDomain { loop (i = usize(0)) { if (i < n) { finalize_domain(d); continue(i + usize(1)); } else { return d; } } }\n'+M,
'悪 struct の一部を取り出して返す':f('let K { d, n: q } = k; finalize_domain(d); return k;','k: K','K'),
'悪 呼んだ後に古い名前を使う':f('return d;')[:-len(M)]+'fn g(d: LifetimeDomain) -> unit { let w = f(d, usize(2)); finalize_domain(w); finalize_domain(d) }\n'+M,
'悪 返った物を忘れる':f('return d;')[:-len(M)]+'fn g(d: LifetimeDomain) -> unit { let w = f(d, usize(2)); unit }\n'+M,
'良 呼んで終わらせる':f('return d;')[:-len(M)]+'fn g(d: LifetimeDomain) -> unit { let w = f(d, usize(2)); finalize_domain(w); }\n'+M,
'悪 運ぶ物を作り直して続ける':D+'fn f(k: K, n: usize) -> K { loop (c = k, i = usize(0)) { if (i < n) { let K { d, n: q } = c; finalize_domain(d); continue(c, i + usize(1)); } else { return c; } } }\n'+M,
'良 運んで返す':D+'fn f(k: K, n: usize) -> K { loop (c = k, i = usize(0)) { if (i < n) { continue(c, i + usize(1)); } else { return c; } } }\n'+M,
'悪 運んで古い名前を返す':D+'fn f(k: K, n: usize) -> K { loop (c = k, i = usize(0)) { if (i < n) { continue(c, i + usize(1)); } else { return k; } } }\n'+M}
for K in sys.argv[1:]:
    print('==',K)
    for n,t in X.items():
        with tempfile.NamedTemporaryFile('w',suffix='.nl') as h: h.write(t); h.flush(); q=subprocess.run([K,'--check',h.name],capture_output=True,text=True)
        print('!!! 誤受理' if n[0]=='悪' and not q.returncode else '  ',n,q.returncode,q.stderr.split('error')[-1][:100].strip())
