"""乱数が見つけない壊し方のための手書きの例。どれも断るのが正しい（ok=1 は受理が正しい）。python3 handnum.py newlangc…"""
import subprocess,sys
M='\nfn main() -> unit { unit }\n'
R='struct R { a: usize, b: usize }\n'
T=[
('負の商の丸め（上）',0,'fn f(a: i8) -> i8 { let q = a / i8(2); let m = q * i8(2); let d = a - m; i8(127) - d }'),
('負の商の丸め（下）',0,'fn f(a: i8) -> i8 { let q = a / i8(2); let m = q * i8(2); let d = m - a; let e = d + i8(127); e }'),
('正の商の丸め',1,'fn f(a: i8) -> i8 { if (i8(0) <= a) { let q = a / i8(2); let m = q * i8(2); let d = a - m; i8(127) - d } else { a } }'),
('積の順、示していない',0,'fn f(x: u8, y: u8, w: u8) -> u8 { if (x < u8(16) && y < u8(16) && w < u8(16)) { let p = x * w; let q = y * w; q - p } else { w } }'),
('積の順、示した',1,'fn f(x: u8, y: u8, w: u8) -> u8 { if (x < u8(16) && y < u8(16) && w < u8(16) && x <= y) { let p = x * w; let q = y * w; q - p } else { w } }'),
('積の順、1つ分の差が足りない',0,'fn f(x: u8, y: u8, w: u8) -> u8 { if (x < u8(16) && y < u8(16) && w < u8(16) && x <= y) { let p = x * w; let q = y * w; let d = q - p; d - w } else { w } }'),
('積の順、1つ分の差',1,'fn f(x: u8, y: u8, w: u8) -> u8 { if (x < u8(16) && y < u8(16) && w < u8(16) && x < y) { let p = x * w; let q = y * w; let d = q - p; d - w } else { w } }'),
('積の順、因子が違う',0,'fn f(x: u8, y: u8, w: u8, v: u8) -> u8 { if (x < u8(16) && y < u8(16) && w < u8(16) && v < u8(16) && x <= y) { let p = x * w; let q = y * v; q - p } else { w } }'),
]
for n,w,ok in(('書かない','unit',1),('同じ欄に書く','store(r@a, v)',0),('違う欄に書く','store(r@b, v)',1),('関数が書く','g(r, v)',0),('片方の腕で書く','if (c) { store(r@a, v) } else { unit }',0)):
    T.append(('欄を読み直して割る：'+n,ok,R+f'fn g(r: ref<write, R>, v: usize) -> unit {{ store(r@a, v) }}\nfn f(r: ref<write, R>, v: usize, c: bool) -> usize {{ let x = read(r@a); if (usize(0) < x) {{ {w}; let y = read(r@a); v / y }} else {{ v }} }}'))
    T.append(('欄を読み直し、和で食い違う：'+n,ok,R+f'fn g(r: ref<write, R>, v: usize) -> unit {{ store(r@a, v) }}\nfn f(r: ref<write, R>, v: usize, c: bool) -> usize {{ let x = read(r@a); if (x < v) {{ {w}; let y = read(r@a); if (v <= y) {{ usize(1) / usize(0) }} else {{ v }} }} else {{ v }} }}'))
for k in sys.argv[1:]:
    b=0
    for n,ok,t in T:
        q=subprocess.run([k,'--check','/dev/stdin'],input=t+M,capture_output=True,text=True)
        if (q.returncode==0)!=bool(ok): b+=1; print('!!! 誤受理' if not ok else '断る',n,q.stderr.split('\n')[0][:120])
    print(k,len(T),'本、食い違い',b)
