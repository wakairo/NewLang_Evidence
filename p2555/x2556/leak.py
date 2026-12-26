import subprocess,sys,re
S=open('/tmp/int/tests/p2476/specialized/unchecked.nl').read()
F="""struct Box { v: u8 }
fn get(r: ref<read,Node>) -> u8 { read(r@payload) }
fn getf(r: ref<read,u8>) -> u8 { read(r) }
fn mid(r: ref<read,Node>) -> u8 { let q = r@payload; getf(q) }
fn thru(r: ref<read,Node>) -> u8 { if (read(r@payload) > u8(3)) { return u8(1); } else { return u8(0); } }
fn boxed(r: ref<read,Node>) -> Box { let v = read(r@payload); return Box { v: v }; }
fn opt(r: ref<read,Node>) -> Option<u8> { let v = read(r@payload); if (v > u8(3)) { return Option<u8>::Some(v); } else { return Option<u8>::None; } }
fn put(w: ref<write,Box>, r: ref<read,Node>) -> unit { let v = read(r@payload); store(w@v, v); return unit; }
fn puts(w: ref<write,Option<u8>>, r: ref<read,Node>, n: usize) -> unit { let v = read(r@payload); if (n > usize(5)) { store(w, Option<u8>::Some(v)); return unit; } else { store(w, Option<u8>::Some(v)); return unit; } }
fn elem(w: span<write,Box>, i: usize, r: ref<read,Node>) -> unit { if (i < len(w)) { let e = element(w, i); store(e@v, read(r@payload)) } else { unit } }
"""
U="unchecked ref_from_ptr(read, p, s)"
C={
"direct":"read(r@payload)","field":"let q = r@payload; read(q)","call":"get(r)","callf":"getf(r@payload)","mid":"mid(r)","thru":"thru(r)",
"boxed":"let o = boxed(r); o@v","opt":"match opt(r) { Some(k) => { k }, None => { u8(0) }, }",
"put":"let c = Box { v: u8(1) }; let z = loan_write(c) { |w| put(w, r) }; c@v",
"puts":"let c = Option<u8>::Some(u8(1)); let z = loan_write(c) { |w| puts(w, r, n) }; match c { Some(k) => { k }, None => { u8(1) }, }",
"arr":"let c = Array<Box,2>{Box { v: u8(1) }, Box { v: u8(1) }}; let z = loan_write(c) { |w| let t = array_span(w); elem(t, usize(1), r) }; loan_read(c) { |w| let t = array_span(w); if (usize(1) < len(t)) { let e = element(t, usize(1)); read(e@v) } else { u8(1) } }",
"arrin":"let c = Array<Box,2>{Box { v: u8(1) }, Box { v: u8(1) }}; loan_write(c) { |w| let t = array_span(w); if (usize(2) == len(t)) { let e = element(t, usize(1)); store(e@v, get(r)); read(e@v) } else { u8(1) } }",
"loop":"loop (i = usize(0)) { if (i < n) { continue(i + usize(1)); } else { break get(r); } }",
"ifarm":"if (n > usize(7)) { get(r) } else { read(r@payload) }",
}
old=re.search(r"let x = loan_read\(a_life\).*?;\n\s*assert\(x == u8\(7\)\);",S,re.S).group(0)
for cc in sys.argv[1:]:
  print(cc)
  for n,b in C.items():
    out=[]
    for ptr in (U,"ref_from_ptr(read, a, s)"):
      for use in ("let d = u8(10) / x;","if (x > u8(0)) { let d = u8(10) / x; unit } else { unit };"):
        open("l.nl","w").write(F+S.replace(old,f"let x = loan_read(a_life) {{ |s| let r = {ptr}; {b} }};\n{use}")); q=subprocess.run([cc,"--check","l.nl"],capture_output=True,text=True)
        out.append("ok" if not q.returncode else re.search(r"\[([A-Z0-9-]+)\]",q.stderr).group(1)); 
        if n in("arr",) and out[-1] not in("ok",): sys.stderr.write(q.stderr[-160:])
    print(f"{n:8} promise: {out[0]} / guarded {out[1]}   known: {out[2]} / guarded {out[3]}")
