"""くり返しで運ぶ持ち主の中身が、回の途中で変わる形（#2557）と、addr の寿命の手書きの例。悪い例は全部断るのが正しい。 python3 owncases.py newlangc…"""
import subprocess,sys
W='''struct Counter { amount: u32 }
%s
fn work(n: usize, c: bool) -> unit { match try_allocate_one<Counter>() { None => { unit }, Some(g) => { let OneBacking { allocation: a, raw: r } = g; %s } } }
fn main() -> unit { unit }
'''
w=lambda r,k:f'loan_read({r}) {{ |s| storage_write_byte(s, usize({k}), byte(u8(1))); unit }}; '
q=lambda r,k:f'loan_read({r}) {{ |s| let v = storage_read_byte(s, usize({k})); unit }}; '
sh=lambda r:f'loan_read({r}) {{ |s| copy_raw_bytes(s, usize(0), s, usize(1), usize(1)); unit }}; '
IN='let slot = into_slot<Counter>(r); let d = lifetime_domain(); let cell = loan_read(d) { |s| initialize(slot, Counter { amount: u32(9) }, s) }; '
RD='let z = loan_read(d) { |s| let k = ref_from_ptr(read, %s, s); read(k@amount) }; '
OUT='let e = loan_exclusive_read(d) { |s| destroy(%s, s) }; let b = erase_slot<Counter>(e); finalize_domain(d); deallocate(a, b); unit'
C=[
('正','運ぶ Storage に書いて、次の回で読む（最初の回は読まない前に書く）',w('r',0)+'loop (i = usize(0), m = r) { '+q('m',0)+'if (i < n) { continue(i + usize(1), m); } else { deallocate(a, m); break unit; } }; unit'),
('誤','運ぶ Storage の、書いたバイトを回の終わりに消す',w('r',0)+'loop (i = usize(0), m = r) { '+q('m',0)+sh('m')+'if (i < n) { continue(i + usize(1), m); } else { deallocate(a, m); break unit; } }; unit'),
('誤','運ぶ Storage を、回の中で初めて書き、出てから読む（0回かもしれない）','let t = loop (i = usize(0), m = r) { if (i < n) { '+w('m',0)+'continue(i + usize(1), m); } else { break m; } }; '+q('t',0)+'deallocate(a, t); unit'),
('誤','片付けた物を次の回へ','loop (i = usize(0), m = r, k = a) { deallocate(k, m); if (i < n) { continue(i + usize(1), m, k); } else { break unit; } }; unit'),
('正','値を入れた ptr を外に置き、寿命を運ぶ',IN+'let f = loop (i = usize(0), dd = d) { '+RD.replace('(d)','(dd)')%'cell'+'if (i < n) { continue(i + usize(1), dd); } else { break dd; } }; '+OUT.replace('(d)','(f)')%'cell'),
('誤','寿命を運び、回の中で値を壊す',IN+'loop (i = usize(0), dd = d) { '+RD.replace('(d)','(dd)')%'cell'+'let e = loan_exclusive_read(dd) { |s| destroy(cell, s) }; let b = erase_slot<Counter>(e); if (i < n) { continue(i + usize(1), dd); } else { finalize_domain(dd); deallocate(a, b); break unit; } }; unit'),
('誤','寿命を終えて、新しい寿命を渡し、前の ptr を使う',IN+'loop (i = usize(0), dd = d) { '+RD.replace('(d)','(dd)')%'cell'+'if (i < n) { finalize_domain(dd); let nd = lifetime_domain(); continue(i + usize(1), nd); } else { break unit; } }; unit'),
('誤','Slot を運び、回の中で入れて、戻さない',"let slot = into_slot<Counter>(r); let d = lifetime_domain(); loop (i = usize(0), t = slot) { let cell = loan_read(d) { |s| initialize(t, Counter { amount: u32(9) }, s) }; if (i < n) { continue(i + usize(1), t); } else { break unit; } }; unit"),
('誤','同じ物を2つの変数へ','loop (i = usize(0), m = r, k = r) { deallocate(a, m); break unit; }; unit'),
('誤','2つの出口の片方だけ片付ける','loop (i = usize(0), m = r) { if (c) { deallocate(a, m); break unit; } else { break unit; } }; unit'),
('誤','2つの break が違う物を渡し、ほかを忘れる','let t = loop (i = usize(0), m = r) { if (c) { break m; } else { deallocate(a, m); return unit; } }; unit'),
('誤','addr: 壊した ptr',IN+OUT.replace('; unit','')%'cell'+'; let x = addr(cell); unit'),
('正','addr: 生きた ptr',IN+'let x = addr(cell); '+OUT%'cell'),
('正','addr: 壊す前に取り、後で比べる',IN+'let x = addr(cell); '+OUT.replace('; unit','')%'cell'+'; let same = x == x; unit'),
('誤','addr が同じなら、壊した ptr を使ってよいとみなす',IN+'let x = addr(cell); let e0 = loan_exclusive_read(d) { |s| destroy(cell, s) }; let c2 = loan_read(d) { |s| initialize(e0, Counter { amount: u32(9) }, s) }; if (x == addr(c2)) { '+RD%'cell'+'unit } else { unit }; '+OUT%'c2'),
('正','同じ形で、新しい ptr を使う',IN+'let x = addr(cell); let e0 = loan_exclusive_read(d) { |s| destroy(cell, s) }; let c2 = loan_read(d) { |s| initialize(e0, Counter { amount: u32(9) }, s) }; if (x == addr(c2)) { '+RD%'c2'+'unit } else { unit }; '+OUT%'c2'),
('誤','addr を ptr として使う',IN+'let x = addr(cell); '+RD%'x'+OUT%'cell'),
('誤','addr で割る・足す',IN+'let x = addr(cell); let y = x + usize(1); '+OUT%'cell'),
('誤','くり返しで ptr を運び、寿命の後に addr',IN+'let e = loan_exclusive_read(d) { |s| destroy(cell, s) }; let b = erase_slot<Counter>(e); loop (i = usize(0)) { let x = addr(cell); if (i < n) { continue(i + usize(1)); } else { break unit; } }; finalize_domain(d); deallocate(a, b); unit'),
]
bad=0
for N in sys.argv[1:]:
    print('==',N)
    for g,k,b in C:
        t=W%('',b); p=subprocess.run([N,'--check','/dev/stdin'],input=t,capture_output=True,text=True); ok=p.returncode==0
        print('!!!' if ok and g=='誤' else '残 ' if not ok and g=='正' else '   ',g,k,'受理' if ok else p.stderr[p.stderr.index('['):][:110].strip())
