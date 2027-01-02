struct Instr { op: u8, slot: usize, value: i64 }
fn emit(code: span<write,Instr>, i: usize, instr: Instr) -> bool {
    if (i < len(code)) {
    let e = element(code, i); let count = e@slot;
    let at = read(count);
    if (at < len(code)) { store(element(code, at), instr); store(count, read(count) + len(code) + usize(18446744073709551615)); true } else { false }
    } else { false }
}
export(c) fn go(a: usize, b: usize) -> bool { let t = Array<Instr,3>{Instr { op: u8(1), slot: a, value: i64(0) }, Instr { op: u8(1), slot: usize(1), value: i64(0) }, Instr { op: u8(1), slot: usize(2), value: i64(0) }}; loan_write(t) { |w| emit(array_span(w), b, Instr { op: u8(2), slot: usize(0), value: i64(0) }) } }
