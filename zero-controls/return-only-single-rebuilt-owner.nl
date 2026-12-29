struct Owned { n: usize, life: LifetimeDomain }
fn run() -> usize {
    let orig = Owned { n: usize(0), life: lifetime_domain() };
    loop (s = orig) {
        let Owned { n, life } = s;
        if (n < usize(2)) {
            continue(Owned { n: n + usize(1), life: life });
        } else {
            finalize_domain(life);
            return usize(132);
        }
    }
}
fn main() -> unit { let result = run(); assert(result == usize(132)); }
