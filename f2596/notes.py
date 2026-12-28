"""来ない腕の注意が、真になりうる条件を指さないか、正しい注意が消えないかの19組（#2611）。python3 notes.py 基準 候補"""
import subprocess,sys
L='let k = { loop (i = usize(0)) { if (i < usize(2)) { continue(usize(0)); } else { break i; } } };'
R='let k = loop (i = usize(0)) { if (n == i) { return usize(0); } else { unit }; if (i == usize(1)) { break i; } else { unit }; continue(i); };'
C={ # 正＝条件が本当に来ない 誤＝条件は真になる
'誤 くり返しの後':'fn f(n: usize) -> usize { if (usize(3) <= n) { %s k - usize(9) } else { usize(0) } }'%R,
'誤 入れ子の外':'fn f(n: usize, c: bool) -> usize { if (c) { if (usize(3) <= n) { %s k - usize(9) } else { usize(0) } } else { usize(0) } }'%R,
'誤 match':'fn f(n: usize, v: V) -> usize { match v { A(x) => { %s k - usize(9) }, B => { usize(0) }, } }'%R,
'誤 条件なし':'fn f(n: usize) -> usize { %s k - usize(9) }'%R,
'誤 後の条件も真になりうる':'fn f(n: usize, c: bool) -> usize { %s if (c) { k - usize(9) } else { usize(0) } }'%R,
'正 くり返しの後の本当に来ない条件':'fn f(n: usize) -> usize { %s if (n < n) { k - usize(9) } else { usize(0) } }'%R,
'正 くり返しの前の来ない条件':'fn f(n: usize) -> usize { if (n < n) { %s k - usize(9) } else { usize(0) } }'%R,
'正 同じ':'fn f(n: usize) -> usize { if (n < n) { n - usize(9) } else { usize(0) } }',
'正 型の端':'fn f(x: u8, n: usize) -> usize { if (u8(255) < x) { n - usize(9) } else { usize(0) } }',
'正 2つの条件':'fn f(n: usize, m: usize) -> usize { if (n < m) { if (m < n) { n - usize(9) } else { usize(0) } } else { usize(0) } }',
'正 assertの後':'fn f(n: usize, m: usize) -> usize { assert(n < usize(3)); if (usize(5) < n) { m - usize(9) } else { usize(0) } }',
'正 letの後':'fn f(n: usize, m: usize) -> usize { let k = n % usize(4); if (usize(5) < k) { m - usize(9) } else { usize(0) } }',
'正 returnの後':'fn f(n: usize, m: usize) -> usize { if (usize(5) < n) { return usize(0); } else { unit }; if (usize(5) < n) { m - usize(9) } else { usize(0) } }',
'正 returnの後のbool':'fn f(c: bool, m: usize) -> usize { if (c) { return usize(0); } else { unit }; if (c) { m - usize(9) } else { usize(0) } }',
'正 呼出しの後':'fn cap(n: usize) -> usize { if (n > usize(7)) { return usize(7); } else { unit }; return n; }\nfn f(n: usize, m: usize) -> usize { let k = cap(n); if (usize(7) < k) { m - usize(9) } else { usize(0) } }',
'正 くり返しの中':'fn f(n: usize, m: usize) -> usize { loop (i = usize(0)) { if (i < usize(9)) { if (usize(20) < i) { let z = m - usize(9); unit } else { unit }; continue(i + usize(1)); } else { break i; } } }',
'正 長さ':'fn f(s: span<read,u8>, m: usize) -> usize { if (usize(3) < len(s)) { if (len(s) < usize(2)) { m - usize(9) } else { usize(0) } } else { usize(0) } }',
'正 合流の後':'fn f(c: bool, m: usize) -> usize { let k = if (c) { usize(1) } else { usize(2) }; if (usize(3) < k) { m - usize(9) } else { usize(0) } }',
'正 書いた後':'fn f(a: ref<write,usize>, m: usize) -> usize { store(a, usize(3)); if (read(a) < usize(2)) { m - usize(9) } else { usize(0) } }',
}
for k,b in C.items():
    t='sum V { A(usize), B, }\n'+b+'\nfn main() -> unit { unit }\n'; o=[]
    for z in sys.argv[1:3]:
        q=subprocess.run([z,'--check','/dev/stdin'],input=t,capture_output=True,text=True); e=q.stderr.strip(); o.append((q.returncode,e.split(':',1)[1][:12]+('注' if 'UNENT' in e else e.split('[')[1][:30]) if e else '-'))
    print(k,o,'<<<' if o[0]!=o[1] else '')
