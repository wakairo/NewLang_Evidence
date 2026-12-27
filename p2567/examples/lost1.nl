struct Own { d: LifetimeDomain, k: u8 }
fn end_own(o: Own) -> unit { let Own { d, k } = o; finalize_domain(d) }
fn same(o: LifetimeDomain) -> LifetimeDomain { o }
fn f(n: u8, c: bool) -> u8 {
let o1 = Own { d: lifetime_domain(), k: u8(1) };
let r4 = loop (i2 = u8(0), p3 = o1) {
if (i2 < u8(3)) {
end_own(p3);
break i2; } else {
continue(i2 + u8(1), p3); } };
return n;
}
fn main() -> unit { unit }
