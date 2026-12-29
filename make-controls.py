"""Freeze independent integration cases and allocation/failure oracle."""
from pathlib import Path
import json

out = Path("cases")
out.mkdir()
index = {}
def write(label, program, good, expected, trace=None):
    (out / (label + ".nl")).write_text(program)
    row = {"language": "accept" if good else "reject", "expected": expected}
    if trace is not None:
        row["trace"] = trace
    index[label] = row

program = """struct Anchor { id: u8 }
struct Scratch { bytes: u64 }
struct Ticket { p: ptr<Anchor>, d: LifetimeDomain, a: Allocation, last: u8 }
sum Parcel { Settled(HeapArray<u8>), NoArray, }

fn choose(old: HeapArray<u8>, short: bool) -> Parcel {
    match try_heap_array<u8>(usize(2)) {
        None => { release_heap(old); Parcel::NoArray },
        Some(fresh) => {
            if (short) {
                release_heap(old);
                Parcel::Settled(fresh)
            } else {
                release_heap(fresh);
                Parcel::Settled(old)
            }
        },
    }
}

fn relay(old: HeapArray<u8>, short: bool) -> Parcel { choose(old, short) }

fn look(short: bool) -> u8 {
    match try_heap_array<u8>(usize(7)) {
        None => { u8(0) },
        Some(old) => {
            loan_write(old) { |w| store(element(array_span(w), usize(3)), u8(83)); };
            let old_length = loan_read(old) { |v| len(array_span(v)) };
            match relay(old, short) {
                NoArray => { u8(0) },
                Settled(array) => {
                    let length = loan_read(array) { |v| len(array_span(v)) };
                    let got = loan_read(array) { |v|
                        let data = array_span(v);
                        if (usize(3) < len(data)) { read(element(data, usize(3))) }
                        else { u8(59) }
                    };
                    if (short) { assert(length == usize(2) && got == u8(59)) }
                    else { assert(length == usize(7) && got == u8(83)) };
                    release_heap(array);
                    got
                },
            }
        },
    }
}

fn combined(short: bool, left: bool) -> usize {
    match try_allocate_one<Anchor>() {
        None => { usize(0) },
        Some(node) => {
            let OneBacking { allocation: root, raw: grant } = node;
            match try_allocate_one<Scratch>() {
                None => { deallocate(root, grant); usize(12) },
                Some(scratch) => {
                    let OneBacking { allocation: raw_token, raw: bytes } = scratch;
                    loan_read(bytes) { |w| storage_write_byte(w, usize(0), byte(u8(31))); unit };
                    let place = into_slot<Anchor>(grant);
                    let life = lifetime_domain();
                    let address = loan_read(life) { |v| initialize(place, Anchor { id: u8(61) }, v) };
                    let first = Ticket { p: address, d: life, a: root, last: u8(1) };
                    let after = loop (n = usize(0), owner = first, seen = u8(1)) {
                        let Ticket { p, d, a, last } = owner;
                        if (n < usize(2)) {
                            let v = look(short);
                            if (v == u8(0)) {
                                let empty = loan_exclusive_read(d) { |e| destroy(p, e) };
                                let raw = erase_slot<Anchor>(empty);
                                finalize_domain(d);
                                deallocate(raw_token, bytes);
                                deallocate(a, raw);
                                return usize(41);
                            } else {
                                continue(n + usize(1), Ticket { p: p, d: d, a: a, last: v }, v);
                            }
                        } else {
                            if (left) {
                                loan_read(bytes) { |w| storage_write_byte(w, usize(1), byte(u8(91))); unit };
                                break Ticket { p: p, d: d, a: a, last: seen };
                            } else {
                                loan_read(bytes) { |w| storage_write_byte(w, usize(1), byte(u8(107))); unit };
                                break Ticket { p: p, d: d, a: a, last: last };
                            }
                        }
                    };
                    let Ticket { p, d, a, last } = after;
                    let entry = loan_read(bytes) { |v| u8(storage_read_byte(v, usize(0))) };
                    let fork = loan_read(bytes) { |v| u8(storage_read_byte(v, usize(1))) };
                    let id = loan_read(d) { |v| let root = ref_from_ptr(read, p, v); read(root@id) };
                    assert(id == u8(61) && entry == u8(31));
                    if (left) { assert(fork == u8(91)) } else { assert(fork == u8(107)) };
                    if (short) { assert(last == u8(59)) } else { assert(last == u8(83)) };
                    let empty = loan_exclusive_read(d) { |e| destroy(p, e) };
                    let raw = erase_slot<Anchor>(empty);
                    finalize_domain(d);
                    deallocate(raw_token, bytes);
                    deallocate(a, raw);
                    usize(last)
                },
            }
        },
    }
}

fn main() -> unit {
    let left = combined(false, true);
    let right = combined(true, false);
    assert(left == usize(83) || left == usize(0) || left == usize(12) || left == usize(41));
    assert(right == usize(59) || right == usize(0) || right == usize(12) || right == usize(41))
}
"""
def predict(fault):
    events = []
    count = 0
    def allocation():
        nonlocal count
        count += 1
        if count == fault:
            events.append(f"N{count}")
            return None
        events.append(f"A{count}")
        return count
    def release(item):
        events.append(f"F{item}")
    for short in (False, True):
        root = allocation()
        if root is None:
            continue
        scratch = allocation()
        if scratch is None:
            release(root)
            continue
        for _ in range(2):
            old = allocation()
            if old is None:
                break
            new = allocation()
            if new is None:
                release(old)
                break
            if short:
                release(old)
                release(new)
            else:
                release(new)
                release(old)
        release(scratch)
        release(root)
    return " ".join(events)

write("active-owner-and-returned-array", program, True,
      "same root with independent Copy carry; a locally consumed returned HeapArray every iteration; common raw Break and earlier Return",
      {str(n):predict(n) for n in range(13)})
write("active-loop-stale-array-bound", program.replace("usize(3) < len(data)", "usize(3) < old_length"), False,
      "source array length 7 cannot authorize index 3 on a fresh returned array of length 2")
write("active-loop-raw-gap", program.replace(
    "                                loan_read(bytes) { |w| storage_write_byte(w, usize(1), byte(u8(107))); unit };\n", ""), False,
      "returned owner still matches, but the right Break did not define offset 1 in unrelated raw storage")
write("active-loop-result-drop", program.replace("                    release_heap(array);\n                    got", "                    got"), False,
      "the consumed sum's live HeapArray payload must be released independently of the enclosing loop's root")
(out / "oracle.json").write_text(json.dumps(index, indent=2) + "\n")
