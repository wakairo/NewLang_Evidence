// Refused today: P7-SINGULAR-REF-PRECISION. Sections 25.6 (element gives a ref) and
// 17.1 (r@label for a scoped ref) seem to allow it. spans.nl writes whole tokens instead.
struct Tok { kind: u32, start: i32 }
fn set(t: span<write,Tok>, at: usize) -> unit {
    if (at < len(t)) {
        let e = element(t, at);
        store(e@start, i32(1))
    } else { unit }
}
