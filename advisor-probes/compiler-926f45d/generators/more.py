import subprocess,re,time
def chk(b,t):
    open('/tmp/n/z.nl','w').write(t);t0=time.time();r=subprocess.run([f'/tmp/w/b_{b}/newlangc','--check','/tmp/n/z.nl'],capture_output=True,text=True,timeout=60)
    m=re.search(r':(\d+):(\d+)-\S+ .*?\[([A-Z0-9-]+)\]:? ?(.*)',r.stderr+r.stdout);return ('OK' if not r.returncode else f'{m[3]}@{m[1]}:{m[2]} {m[4][:90]}'),round(time.time()-t0,2)
M='\nfn main() -> unit { unit }\n'
T={
'const_false (T example)':'fn f(y: u8) -> u8 { let k = loop (i = u8(0), m = y, o = y) { if (i < u8(2)) { if (o < u8(0)) { break m; } else { break o; } } else { break u8(0); } }; y - k }',
'nested, outer continues, trivial':'fn f(n: usize) -> usize { loop (i = usize(0)) { if (i < usize(3)) { loop (j = usize(0)) { if (j < usize(3)) { continue(j + usize(1)); } else { break unit; } }; continue(i + usize(1)); } else { return i; } } }',
'same, inner in helper':'fn g() -> unit { loop (j = usize(0)) { if (j < usize(3)) { continue(j + usize(1)); } else { return unit; } } }\nfn f(n: usize) -> usize { loop (i = usize(0)) { if (i < usize(3)) { g(); continue(i + usize(1)); } else { return i; } } }',
'i == len':'fn f(s: span<read,u8>) -> usize { loop (i = usize(0)) { if (i == len(s)) { return i; } else { let c = read(element(s, i)); continue(i + usize(1)); } } }',
'i >= len':'fn f(s: span<read,u8>) -> usize { loop (i = usize(0)) { if (i >= len(s)) { return i; } else { let c = read(element(s, i)); continue(i + usize(1)); } } }',
}
for n,t in T.items(): print(n,chk('old',t+M),chk('new',t+M))
