struct Item { data: HeapArray<u8>, code: u32 }
sum Reply { Done(u32), Refused(Item), }
fn ask(d: HeapArray<u8>, ok: bool) -> Reply {
    if (ok) { release_heap(d); Reply::Done(u32(1)) } else { Reply::Refused(Item { data: d, code: u32(4) }) }
}
fn run(d: HeapArray<u8>, ok: bool) -> u32 {
    match ask(d, ok) {
        Done(n) => { n },
        Refused(i) => {
            let Item { data, code } = i;
            code
        },
    }
}
fn main() -> unit { unit }
