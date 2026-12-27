"""rec.py NEWLANGC: 再帰を許す時の土台を見る。関数の定義だけの検査が、呼出し側の条件を当てにしていないか。"""
import re,subprocess,sys
C=sys.argv[1]
M='export(c) fn z(n: u8) -> u8 { n }\n'
N='struct Node { v: u8, next: Option<ptr<Node>> }\n'
X=[
('自分を呼ぶ：階乗の形','fn f(n: u8) -> u8 { if (n == u8(0)) { u8(0) } else { f(n - u8(1)) } }\n'),
('互いに呼ぶ','fn a(n: u8) -> u8 { if (n == u8(0)) { u8(0) } else { b(n - u8(1)) } }\nfn b(n: u8) -> u8 { a(n) }\n'),
('呼ばれない再帰でも断るか','fn f(n: u8) -> u8 { f(n) }\n'),
('定義：確かめの無い割り算','fn f(d: u8) -> u8 { u8(10) / d }\n'),
('定義：確かめの無い添字','fn f(s: span<read,u8>, i: usize) -> u8 { read(element(s, i)) }\n'),
('定義：確かめた添字','fn f(s: span<read,u8>, i: usize) -> u8 { if (i < len(s)) { read(element(s, i)) } else { u8(0) } }\n'),
('定義：重なりうる ref の書込みの後の割り算','fn f(a: ref<write,Array<u8,1>>, b: ref<read,Array<u8,1>>) -> u8 { let s = array_span(a); let t = array_span(b); if (read(element(t, usize(0))) != u8(0)) { store(element(s, usize(0)), u8(0)); u8(10) / read(element(t, usize(0))) } else { u8(0) } }\n'),
('定義：重なりうる span の書込みの後の割り算','fn f(a: span<write,u8>, b: span<read,u8>) -> u8 { if (usize(0) < len(a) && usize(0) < len(b)) { if (read(element(b, usize(0))) != u8(0)) { store(element(a, usize(0)), u8(0)); u8(10) / read(element(b, usize(0))) } else { u8(0) } } else { u8(0) } }\n'),
('定義：受け取った ptr から参照を得る',N+'fn f(p: ptr<Node>, d: ref<read,LifetimeDomain>) -> u8 { let r = ref_from_ptr(read, p, d); read(r@v) }\n'),
('定義：同じ事を unchecked で',N+'fn f(p: ptr<Node>, d: ref<read,LifetimeDomain>) -> u8 { let r = unchecked ref_from_ptr(read, p, d); read(r@v) }\n'),
]
for n,t in X:
    open('a.nl','w').write(t+M); q=subprocess.run([C,'--check','a.nl'],capture_output=True,text=True)
    m=re.search(r'\[([A-Z0-9-]+)\]: (.*)',q.stdout+q.stderr); print(n,'受理' if not q.returncode else m[0],sep='\t')
