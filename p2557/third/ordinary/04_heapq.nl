struct Task { due: u32, id: u32 }
struct Queue { items: HeapArray<Task>, used: usize }
fn swap_at(s: span<write,Task>, i: usize, j: usize) -> unit {
    if (i >= len(s) || j >= len(s)) { return unit; } else { unit };
    let a = read(element(s, i));
    let b = read(element(s, j));
    store(element(s, i), b);
    store(element(s, j), a);
}
fn due_at(s: span<write,Task>, i: usize) -> u32 {
    if (i >= len(s)) { return u32(4294967295); } else { unit };
    let e = element(s, i);
    read(e@due)
}
fn up(s: span<write,Task>, from: usize) -> unit {
    loop (i = from) {
        if (i == usize(0) || i >= len(s)) { break unit; } else { unit };
        let parent = { i - usize(1) } / usize(2);
        if (due_at(s, parent) <= due_at(s, i)) { break unit; } else { unit };
        swap_at(s, parent, i);
        continue(parent);
    }
}
fn down(s: span<write,Task>, used: usize) -> unit {
    loop (i = usize(0)) {
        if (i >= used || used > usize(1000000)) { break unit; } else { unit };
        let l = { i * usize(2) } + usize(1);
        if (l >= used) { break unit; } else { unit };
        let r = l + usize(1);
        let least = if (r < used) { if (due_at(s, r) < due_at(s, l)) { r } else { l } } else { l };
        if (due_at(s, i) <= due_at(s, least)) { break unit; } else { unit };
        swap_at(s, i, least);
        continue(least);
    }
}
fn add(q: ref<write,Queue>, t: Task) -> bool {
    let s = array_span(q@items);
    let n = read(q@used);
    if (n >= len(s)) { return false; } else { unit };
    store(element(s, n), t);
    store(q@used, n + usize(1));
    up(s, n);
    true
}
fn next(q: ref<write,Queue>) -> Option<Task> {
    let s = array_span(q@items);
    let n = read(q@used);
    if (n == usize(0) || n > len(s)) { return Option<Task>::None; } else { unit };
    let top = read(element(s, usize(0)));
    let last = read(element(s, n - usize(1)));
    store(element(s, usize(0)), last);
    store(q@used, n - usize(1));
    down(s, n - usize(1));
    Option<Task>::Some(top)
}
fn main() -> unit {
    match try_heap_array<Task>(usize(8)) {
        None => { unit },
        Some(h) => {
            let q = Queue { items: h, used: usize(0) };
            let first = loan_write(q) { |w|
                add(w, Task { due: u32(30), id: u32(1) });
                add(w, Task { due: u32(10), id: u32(2) });
                add(w, Task { due: u32(20), id: u32(3) });
                next(w)
            };
            let Queue { items, used } = q;
            release_heap(items);
            match first { None => { assert(false); }, Some(t) => { let id = t@id; assert(id == u32(2)); } }
        },
    }
}
