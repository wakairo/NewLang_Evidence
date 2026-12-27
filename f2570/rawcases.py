# 覚えた番号の取り違えと、写しの届く範囲の手書きの例（#2576）。すべて断るのが正しい。V の1つ目が候補、残りは守りを外した版
import subprocess
P='''struct Counter { amount: u32 }
sum T { A(usize), B(usize), C }
fn g(x: usize) -> usize { let y = x %% usize(4); { y + usize(1) } %% usize(4) }
fn work(k: usize, m: usize, c: bool, t: T) -> unit {
 if (k < usize(4) && m < usize(4)) { unit } else { return unit; };
 match try_allocate_one<Counter>() { None => { unit }, Some(g1) => { let OneBacking { allocation: a1, raw: r1 } = g1;
 match try_allocate_one<Counter>() { None => { unit }, Some(g2) => { let OneBacking { allocation: a2, raw: r2 } = g2;
 loan_read(r1) { |s| loan_read(r2) { |d| %s unit } };
 deallocate(a2, r2); unit }, };
 deallocate(a1, r1); unit }, }
}
fn main() -> unit { unit }
'''
w=lambda n,j:f'storage_write_byte({n}, {j}, byte(u8(1))); '
r=lambda n,j:f'let v = storage_read_byte({n}, {j}); '
al=lambda n:''.join(w(n,f'usize({i})') for i in range(4))
D={}
for pad in range(0,7):
    p=''.join(f'let q{i} = g(m); ' for i in range(pad))
    D[f'if {pad}']='if (c) { let j = g(k); '+w('s','j')+'unit } else { let l = g(m); '+w('s','l')+'unit }; '+p+'let z = g(m); '+r('s','z')
    D[f'if同じ {pad}']='if (c) { let j = g(k); '+w('s','j')+'unit } else { let l = g(k); '+w('s','l')+'unit }; '+p+'let z = g(m); '+r('s','z')
    D[f'match {pad}']='match t { A(x) => { let j = x % usize(4); '+w('s','j')+'unit }, B(x) => { let j = x % usize(4); '+w('s','j')+'unit }, C => { let e = usize(1); let j = g(k); '+w('s','j')+'unit }, }; '+p+'let z = g(m); '+r('s','z')
    D[f'match値 {pad}']='let z0 = match t { A(x) => { let j = x % usize(4); '+w('s','j')+'m }, B(x) => { let j = x % usize(4); '+w('s','j')+'k }, C => { let j = g(k); '+w('s','j')+'k }, }; '+p+r('s','z0')
    D[f'if値 {pad}']='let z0 = if (c) { let j = g(k); '+w('s','j')+'m } else { let l = g(m); '+w('s','l')+'k }; '+p+r('s','z0')
    D[f'loop {pad}']='loop (i = usize(0)) { let j = g(i); '+p+'if (usize(0) < i) { '+r('s','j')+'unit } else { unit }; '+w('s','j')+'if (i < usize(3)) { continue(i + usize(1)); } else { break unit; } }; '
    D[f'loop i {pad}']='loop (i = usize(0)) { if (i < usize(4)) { if (usize(0) < i) { '+p+r('s','i')+'unit } else { unit }; '+w('s','i')+'continue(i + usize(1)); } else { break unit; } }; '
    D[f'loop出口 {pad}']='loop (i = usize(0)) { let j = g(i); '+w('s','j')+'if (i < usize(3)) { continue(i + usize(1)); } else { break unit; } }; '+p+'let z = g(m); '+r('s','z')
for a in range(2,4):
    D[f'写し {a}']=al('d')+f'copy_raw_bytes(d, k % usize({5-a}), s, usize(0), usize({a})); '+''.join(f'let v{i} = storage_read_byte(d, usize({i})); ' for i in (3,))
    D[f'写し元 {a}']=al('d')+w('s','usize(0)')+w('s','usize(1)')+f'copy_raw_bytes(d, usize(0), s, k % usize({5-a}), usize({a})); '+r('d','usize(1)')
V=['/tmp/c78-b/newlangc']+[f'/tmp/mr{i}/b/newlangc' for i in range(1,8)]
for k,b in D.items():
    o=[]
    for N in V:
        q=subprocess.run([N,'--check','/dev/stdin'],input=P%b,capture_output=True,text=True); o.append('受理' if q.returncode==0 else q.stderr.split('[')[1].split(']')[0].replace('P4-UNSPECIFIED-READ','-'))
    if o[0]=='受理' or '受理' in o or o[0]!='-': print(k,o)
print(len(D))
