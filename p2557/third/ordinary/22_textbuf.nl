struct Text { data: HeapArray<u8>, used: usize }
sum Outcome { Fine, NoMemory, TooBig, }
fn create(cap: usize) -> Option<Text> {
    match try_heap_array<u8>(cap) {
        None => { Option<Text>::None },
        Some(d) => { Option<Text>::Some(Text { data: d, used: usize(0) }) },
    }
}
fn append(t: ref<write,Text>, from: span<read,u8>) -> bool {
    let to = array_span(t@data);
    let used = read(t@used);
    if (used > len(to)) { return false; } else { unit };
    if (len(from) > { len(to) - used }) { return false; } else { unit };
    copy_elements(subspan(to, used, len(from)), from);
    store(t@used, used + len(from));
    true
}
fn number(t: ref<write,Text>, n: u64) -> bool {
    let digits = Array<u8,20>{u8(0),u8(0),u8(0),u8(0),u8(0),u8(0),u8(0),u8(0),u8(0),u8(0),u8(0),u8(0),u8(0),u8(0),u8(0),u8(0),u8(0),u8(0),u8(0),u8(0)};
    let first = loan_write(digits) { |w| write_digits(array_span(w), n) };
    if (first > usize(20)) { return false; } else { unit };
    loan_read(digits) { |r| append(t, subspan(array_span(r), first, usize(20) - first)) }
}
fn write_digits(s: span<write,u8>, n: u64) -> usize {
    loop (at = len(s), left = n) {
        if (at == usize(0) || at > len(s)) { return at; } else { unit };
        let i = at - usize(1);
        store(element(s, i), u8(48) + u8(left % u64(10)));
        if (left < u64(10)) { return i; } else { continue(i, left / u64(10)); }
    }
}
fn trim(t: ref<write,Text>) -> unit {
    let s = array_span(t@data);
    loop (n = read(t@used)) {
        if (n == usize(0) || n > len(s)) { break unit; } else { unit };
        if (read(element(s, n - usize(1))) == u8(32)) { store(t@used, n - usize(1)); continue(n - usize(1)); } else { break unit; }
    }
}
fn starts(t: ref<read,Text>, with: span<read,u8>) -> bool {
    let s = array_span(t@data);
    if (read(t@used) > len(s) || len(with) > read(t@used)) { return false; } else { unit };
    loop (i = usize(0)) {
        if (i >= len(with) || i >= len(s)) { return true; } else { unit };
        if (read(element(s, i)) == read(element(with, i))) { continue(i + usize(1)); } else { return false; }
    }
}
fn main() -> unit {
    match create(usize(32)) {
        None => { unit },
        Some(t) => {
            let word = Array<u8,3>{u8(120), u8(61), u8(32)};
            let ok = loan_read(word) { |r| loan_write(t) { |w| let a = append(w, array_span(r)); trim(w); a && number(w, u64(1205)) } };
            let two = Array<u8,3>{u8(120), u8(61), u8(49)};
            let has = loan_read(two) { |r| loan_read(t) { |x| starts(x, array_span(r)) } };
            let Text { data, used } = t;
            release_heap(data);
            assert(ok);
            assert(has);
            assert(used == usize(6));
        },
    }
}
