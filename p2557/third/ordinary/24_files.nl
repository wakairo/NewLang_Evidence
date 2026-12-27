struct Inode { size: usize, first: usize, used: bool }
struct Disk { blocks: HeapArray<u8>, table: HeapArray<Inode>, next: HeapArray<usize> }
fn block_size() -> usize { usize(64) }
fn none() -> usize { usize(4294967295) }
fn take_block(next: span<write,usize>) -> Option<usize> {
    loop (i = usize(0)) {
        if (i >= len(next)) { return Option<usize>::None; } else { unit };
        if (read(element(next, i)) == usize(0)) { store(element(next, i), none()); return Option<usize>::Some(i); } else { continue(i + usize(1)); }
    }
}
fn open(n: usize) -> Option<Disk> {
    if (n > usize(10000)) { return Option<Disk>::None; } else { unit };
    let b = match try_heap_array<u8>(n * block_size()) { None => { return Option<Disk>::None; }, Some(x) => { x } };
    let t = match try_heap_array<Inode>(usize(8)) { None => { release_heap(b); return Option<Disk>::None; }, Some(x) => { x } };
    let c = match try_heap_array<usize>(n) { None => { release_heap(b); release_heap(t); return Option<Disk>::None; }, Some(x) => { x } };
    Option<Disk>::Some(Disk { blocks: b, table: t, next: c })
}
fn close(d: Disk) -> unit { let Disk { blocks, table, next } = d; release_heap(blocks); release_heap(table); release_heap(next) }
fn write_byte(d: ref<write,Disk>, file: usize, x: u8) -> bool {
    let table = array_span(d@table);
    let next = array_span(d@next);
    let blocks = array_span(d@blocks);
    if (file >= len(table)) { return false; } else { unit };
    let node = element(table, file);
    let size = read(node@size);
    let offset = size % block_size();
    if (size > usize(1000000)) { return false; } else { unit };
    let block = if (offset == usize(0)) {
        match take_block(next) {
            None => { return false; },
            Some(b) => {
                let before = read(node@first);
                if (b >= len(next) || before > usize(10000)) { return false; } else { unit };
                store(element(next, b), if (read(node@used)) { before + usize(1) } else { none() });
                store(node@first, b);
                store(node@used, true);
                b
            },
        }
    } else { read(node@first) };
    if (block > usize(10000)) { return false; } else { unit };
    let at = { block * block_size() } + offset;
    if (at >= len(blocks)) { return false; } else { unit };
    store(element(blocks, at), x);
    store(node@size, size + usize(1));
    true
}
fn main() -> unit {
    match open(usize(4)) {
        None => { unit },
        Some(d) => {
            let n = loan_write(d) { |w|
                loop (i = usize(0)) { if (i >= usize(300)) { break i; } else { unit }; if (write_byte(w, usize(2), u8(7))) { continue(i + usize(1)); } else { break i; } }
            };
            close(d);
            assert(n == usize(256));
        },
    }
}
