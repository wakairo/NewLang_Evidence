import subprocess,re,time
def r(s,n):
    open(n,'w').write(s); t=time.time();q=subprocess.run(['/tmp/w/new/b/newlangc',n],capture_output=True,text=True);t=time.time()-t
    m=re.search(r'\[([A-Z0-9-]+)\]',q.stderr); return ('OK' if q.returncode==0 else m[1] if m else q.stderr[:100])+f' {t:.2f}s '+('' if q.returncode==0 else q.stderr.strip()[-160:])
# call depth
for d in (4,8,10,11,12,14):
    s='fn f0(a: u32) -> u32 { if (a < u32(9)) { a + u32(1) } else { a } }\n'+''.join(f'fn f{i}(a: u32) -> u32 {{ let b = f{i-1}(a); f{i-1}(b) }}\n' for i in range(1,d+1))+f'fn main() -> unit {{ let z = f{d}(u32(1)); unit }}\n'
    print('depth',d,len(s.split('\n')),r(s,f'd{d}.nl'))
# ordinary helper: read a big-endian u16-ish with bounds check, called k times
H="""fn get(s: span<read,u8>, i: usize) -> u32 { if (i < len(s)) { u32(read(element(s, i))) } else { u32(0) } }
fn word(s: span<read,u8>, i: usize) -> u32 { let a = if (i < usize(1000)) { i } else { usize(0) }; let x = get(s, a); let y = get(s, a + usize(1)); let z = get(s, a + usize(2)); let w = get(s, a + usize(3)); let p = x * u32(16777216); let q = y * u32(65536); let r = z * u32(256); let m = p + q; let n = r + w; m + n }
"""
for k in (1,2,4,8,16,24,32,48):
    b=''.join(f'let v{i} = word(s, usize({4*i})); ' for i in range(k))
    s=H+f'fn hdr(s: span<read,u8>) -> u32 {{ {b} v{k-1} }}\nfn main() -> unit {{ unit }}\n'
    print('words',k,len(s),r(s,f'h{k}.nl'))
    s=H+f'fn hdr(s: span<read,u8>) -> u32 {{ {b} v{k-1} }}\nfn main() -> unit {{ let a = Array<u8,4>{{u8(1),u8(2),u8(3),u8(4)}}; loan_read(a) {{ |w| let z = hdr(array_span(w)); unit }}; unit }}\n'
    print('  called from main',k,r(s,f'i{k}.nl'))
