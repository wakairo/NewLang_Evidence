struct S { n: u32 }
fn work(n: u32) -> i32 {
    match try_allocate_one<S>() {
        None => { i32(-1) },
        Some(g) => {
            let OneBacking { allocation, raw } = g;
            let a1 = allocation;
            let r1 = raw;
            match try_allocate_one<S>() {
                None => { deallocate(a1, r1); i32(-1) },
                Some(h) => {
                    let OneBacking { allocation, raw } = h;
                    deallocate(allocation, raw);
                    deallocate(a1, r1);
                    i32(0)
                },
            }
        },
    }
}
fn main() -> unit { let x = work(u32(1)); unit }
