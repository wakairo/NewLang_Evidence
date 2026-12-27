import subprocess,re
M='fn main() -> unit { unit }\n'
T={
'count_plain':'fn f(s: span<read,u8>) -> usize { loop (i = usize(0), n = usize(0)) { if (i < len(s)) { if (read(element(s, i)) == u8(10)) { continue(i + usize(1), n + usize(1)); } else { continue(i + usize(1), n); } } else { break n; } } }',
'count_start1':'fn f(s: span<read,u8>) -> usize { loop (i = usize(0), n = usize(1)) { if (i < len(s)) { if (read(element(s, i)) == u8(10)) { continue(i + usize(1), n + usize(1)); } else { continue(i + usize(1), n); } } else { break n; } } }',
'count_guard':'fn f(s: span<read,u8>) -> usize { loop (i = usize(0), n = usize(0)) { if (i < len(s) && n <= i) { if (read(element(s, i)) == u8(10)) { continue(i + usize(1), n + usize(1)); } else { continue(i + usize(1), n); } } else { break n; } } }',
'filter_store':'fn f(s: span<write,u8>) -> usize { loop (i = usize(0), n = usize(0)) { if (i < len(s)) { let c = read(element(s, i)); if (c != u8(10)) { store(element(s, n), c); continue(i + usize(1), n + usize(1)); } else { continue(i + usize(1), n); } } else { break n; } } }',
'bs_guard':'fn f(a: span<read,u32>, x: u32) -> usize { loop (lo = usize(0), hi = len(a)) { if (lo < hi && hi <= len(a)) { let mid = lo + { hi - lo } / usize(2); if (read(element(a, mid)) < x) { continue(mid + usize(1), hi); } else { continue(lo, mid); } } else { break lo; } } }',
'bs_plain':'fn f(a: span<read,u32>, x: u32) -> usize { loop (lo = usize(0), hi = len(a)) { if (lo < hi) { let mid = lo + { hi - lo } / usize(2); if (read(element(a, mid)) < x) { continue(mid + usize(1), hi); } else { continue(lo, mid); } } else { break lo; } } }',
'reverse':'fn f(a: span<write,u8>) -> unit { loop (i = usize(0), j = len(a)) { if (i < j) { let k = j - usize(1); let x = read(element(a, i)); let y = read(element(a, k)); store(element(a, i), y); store(element(a, k), x); continue(i + usize(1), k); } else { break unit; } } }',
'down_const':'fn f(a: span<read,u8>) -> u8 { loop (j = len(a), m = u8(0)) { if (j == usize(0)) { break m; } else { unit }; let x = read(element(a, j - usize(1))); continue(j - usize(1), if (x > m) { x } else { m }); } }',
'grid':'fn f(a: span<read,u8>, w: usize, h: usize, x: usize, y: usize) -> u8 { if (w > usize(1000) || h > usize(1000)) { return u8(0); } else { unit }; if (len(a) != w * h) { return u8(0); } else { unit }; if (x < w && y < h) { read(element(a, y * w + x)) } else { u8(0) } }',
}
for n,s in T.items():
    open(f'var/{n}.nl','w').write(s+'\n'+M); r=[]
    for b in('d6ccd91','7301264'):
        q=subprocess.run([f'/tmp/b-{b}/newlangc','--check',f'var/{n}.nl'],capture_output=True,text=True); m=re.search(r':(\d+:\d+).*?\[([A-Z0-9-]+)\]',q.stderr); r.append('OK' if q.returncode==0 else m[2])
    print(n,r)
