struct P { i: usize, j: usize }
struct Q { p: P, k: usize }
struct T { data: HeapArray<usize>, used: usize, on: bool }
struct W { t: T, k: usize }
sum S { E, One(P), Two(Q), N(usize) }
fn number(r: ref<write,usize>, n: usize) -> unit { store(r, n) }
fn inner(p: ref<write,P>, n: usize) -> unit { store(p@j, n) }
fn stores(r: ref<write,S>, n: usize) -> unit { match r {
    E => { unit }, One(p) => { store(p@j, n) }, Two(q) => { let a = q@p; store(a@j, n) }, N(k) => { store(k, n) }, } }
fn replaces(r: ref<write,S>, n: usize) -> unit { match r {
    E => { unit }, One(p) => { let o = replace(p@j, n); }, Two(q) => { store(q@p, P { i: n, j: n }) }, N(k) => { unit }, } }
fn lends(r: ref<write,S>, n: usize) -> unit { match r {
    E => { unit }, One(p) => { inner(p, n) }, Two(q) => { inner(q@p, n) }, N(k) => { unit }, } }
fn used(t: ref<write,T>, n: usize) -> unit { store(t@used, n) }
fn renews(t: ref<write,T>, n: usize) -> unit { let o = replace(t@used, n); }
fn turns(t: ref<write,T>, c: bool) -> unit { store(t@on, c) }
fn nested(w: ref<write,W>, n: usize) -> unit { used(w@t, n) }
fn beside(w: ref<write,W>, n: usize) -> unit { store(w@k, n) }
fn flag(r: ref<write,bool>, c: bool) -> unit { store(r, c) }
fn flags(r: ref<write,bool>, c: bool) -> unit { let o = replace(r, c); }
fn trade(r: ref<write,bool>, q: ref<write,bool>) -> unit { swap(r, q) }
fn all(r: ref<write,Array<usize,3>>, a: Array<usize,3>) -> unit { store(r, a) }
fn change(r: ref<write,Array<usize,3>>, a: Array<usize,3>) -> unit { let o = replace(r, a); }
fn raw(r: ref<write,byte>, c: byte) -> unit { store(r, c) }
fn tried(c: bool, x: usize, s: span<read,u8>) -> u8 {
    let a = x < len(s);
    let z = false;
    loan_write(a) { |r| loan_write(z) { |q| trade(r, q) } };
    if (a) { read(element(s, x)) } else { u8(0) }
}
fn main() -> unit {
    let data = Array<u8,1>{u8(9)};
    loan_read(data) { |array|
        let s = array_span(array);
        let below = tried(true, usize(0), s);
        let beyond = tried(true, usize(99), s);
        assert(below == u8(0) && beyond == u8(0));
    }
}
