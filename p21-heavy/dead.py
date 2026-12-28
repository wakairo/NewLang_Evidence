import subprocess
def chk(s,b):
    r=subprocess.run([b+'/newlangc','--check','/dev/stdin'],input=s.encode(),capture_output=True); return r.returncode,(r.stdout+r.stderr).decode()[11:75]
PRE="fn f(x: usize, y: usize) -> usize { if (x < y) { x } else { y } }\nfn m(x: usize, y: usize, h: HeapArray<u8>) -> usize { let v = f(y, x); let r = f(x, y); %s }\nfn main() -> unit { unit }\n"
L="loop (j = usize(0)) { if (j < usize(3)) { %s continue(j + usize(1)); } else { break j; } }"
A={ # errors inside an arm that r > x never enters
 'overflow':"let z = usize(18446744073709551615) + usize(1); unit",
 'scope':"match try_heap_array<u8>(usize(4)) { None => { unit }, Some(k) => { unit } }",
 'twice':"match try_heap_array<u8>(usize(4)) { None => { unit }, Some(k) => { release_heap(k); release_heap(k); unit } }",
 'join':"match try_heap_array<u8>(usize(4)) { None => { unit }, Some(k) => { if (j == usize(1)) { release_heap(k); unit } else { unit } } }",
 'break':"match try_heap_array<u8>(usize(4)) { None => { unit }, Some(k) => { let q = loop (i = usize(0)) { if (i == usize(1)) { release_heap(k); break i; } else { }; if (i == usize(2)) { break i; } else { }; continue(i + usize(1)); }; unit } }",
 'exit':"release_heap(h); unit",
}
for cond in ('r > x','x > x + usize(0)','false','r > x && x < usize(9)'):
  for n,b in A.items():
    for loop in (1,0):
        arm="if (%s) { %s } else { unit };"%(cond,b if loop else b.replace('j ==','v =='))
        body=(L%arm if loop else arm)
        tail="" if n!='exit' else ""
        s=PRE%(("let o = "+body+"; release_heap(h); o") if loop else (body+" release_heap(h); v"))
        print(cond,'|',n,loop,chk(s,'c0'),chk(s,'nb'))
