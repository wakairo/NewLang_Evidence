struct Vm { stack: HeapArray<i64>, depth: usize, pc: usize, steps: usize }
sum Step { Go, Halt(i64), Fault(u8), }
fn push(vm: ref<write,Vm>, v: i64) -> bool {
    let s = array_span(vm@stack);
    let d = read(vm@depth);
    if (d >= len(s)) { return false; } else { unit };
    store(element(s, d), v);
    store(vm@depth, d + usize(1));
    true
}
fn pop(vm: ref<write,Vm>) -> Option<i64> {
    let s = array_span(vm@stack);
    let d = read(vm@depth);
    if (d == usize(0) || d > len(s)) { return Option<i64>::None; } else { unit };
    store(vm@depth, d - usize(1));
    Option<i64>::Some(read(element(s, d - usize(1))))
}
fn binary(vm: ref<write,Vm>, op: u8) -> Step {
    let b = match pop(vm) { None => { return Step::Fault(u8(1)); }, Some(v) => { v } };
    let a = match pop(vm) { None => { return Step::Fault(u8(1)); }, Some(v) => { v } };
    let top = i64(1000000);
    let low = i64(-1000000);
    if (a > top || a < low || b > top || b < low) { return Step::Fault(u8(2)); } else { unit };
    let r = if (op == u8(2)) { a + b } else { if (op == u8(3)) { a - b } else { a * b } };
    if (push(vm, r)) { Step::Go } else { Step::Fault(u8(3)) }
}
fn step(vm: ref<write,Vm>, code: span<read,u8>) -> Step {
    let pc = read(vm@pc);
    if (pc >= len(code)) { return Step::Fault(u8(4)); } else { unit };
    let op = read(element(code, pc));
    store(vm@pc, pc + usize(1));
    if (op == u8(0)) {
        match pop(vm) { None => { return Step::Fault(u8(1)); }, Some(v) => { return Step::Halt(v); } }
    } else { unit };
    if (op == u8(1)) {
        let at = pc + usize(1);
        if (at >= len(code)) { return Step::Fault(u8(4)); } else { unit };
        let v = read(element(code, at));
        store(vm@pc, at + usize(1));
        if (push(vm, i64(v))) { return Step::Go; } else { return Step::Fault(u8(3)); }
    } else { unit };
    if (op <= u8(4)) { binary(vm, op) } else { Step::Fault(u8(5)) }
}
fn run(vm: ref<write,Vm>, code: span<read,u8>) -> Step {
    loop (n = usize(0)) {
        if (n >= usize(1000)) { return Step::Fault(u8(6)); } else { unit };
        match step(vm, code) {
            Go => { continue(n + usize(1)); },
            Halt(v) => { return Step::Halt(v); },
            Fault(c) => { return Step::Fault(c); },
        }
    }
}
fn main() -> unit {
    match try_heap_array<i64>(usize(8)) {
        None => { unit },
        Some(h) => {
            let vm = Vm { stack: h, depth: usize(0), pc: usize(0), steps: usize(0) };
            let code = Array<u8,9>{u8(1), u8(6), u8(1), u8(7), u8(4), u8(1), u8(2), u8(3), u8(0)};
            let end = loan_write(vm) { |w| loan_read(code) { |c| run(w, array_span(c)) } };
            let Vm { stack, depth, pc, steps } = vm;
            release_heap(stack);
            match end { Go => { assert(false); }, Halt(v) => { assert(v == i64(40)); }, Fault(c) => { assert(false); } }
        },
    }
}
