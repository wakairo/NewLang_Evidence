struct Tok { kind: u32, other: u32 }
fn tok(n: u32) -> Tok { Tok { kind: n, other: n } }
fn f(a: ref<write,Tok>, n: u32) -> unit { let p = ptr_from_ref(a@kind); if (n > u32(0)) { f(a, n - u32(1)) } else { unit } }
fn go(i: usize) -> unit {
    let a = Array<Tok,3>{tok(u32(1)), tok(u32(2)), tok(u32(3))};
    loan_write(a) { |w| let t = array_span(w); if (i < len(t)) { f(element(t, i), u32(3)) } else { unit } };
    unit
}
fn main() -> unit { go(usize(1)) }
