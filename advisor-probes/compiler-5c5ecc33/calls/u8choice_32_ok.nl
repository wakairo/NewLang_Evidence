// A runtime choice inserts one node. Removing it always restores the list.
struct Node { next: Option<ptr<Node>>, prev: Option<ptr<Node>>, payload: u8 }

fn insert_after(node: ptr<Node>, place: ptr<Node>, stable: ref<read,LifetimeDomain>) -> unit {
    let target = ref_from_ptr(write, node, stable);
    let before = ref_from_ptr(write, place, stable);
    let after = read(before@next);
    let old_next = replace(target@next, after);
    let old_prev = replace(target@prev, Option<ptr<Node>>::Some(place));
    let old_link = replace(before@next, Option<ptr<Node>>::Some(node));
    match after {
        None => { unit },
        Some(found) => {
            let link = ref_from_ptr(write, found, stable);
            let old = replace(link@prev, Option<ptr<Node>>::Some(node));
            unit
        },
    }
}

fn remove(node: ptr<Node>, stable: ref<read,LifetimeDomain>) -> unit {
    let target = ref_from_ptr(read, node, stable);
    let after = read(target@next);
    let before = read(target@prev);
    match after {
        None => { unit },
        Some(found) => {
            let link = ref_from_ptr(write, found, stable);
            let old = replace(link@prev, before);
            unit
        },
    };
    match before {
        None => { unit },
        Some(found) => {
            let link = ref_from_ptr(write, found, stable);
            let old = replace(link@next, after);
            unit
        },
    }
}

fn next_payload(node: ptr<Node>, stable: ref<read,LifetimeDomain>) -> u8 {
    let target = ref_from_ptr(read, node, stable);
    match read(target@next) {
        None => { u8(0) },
        Some(found) => {
            let link = ref_from_ptr(read, found, stable);
            read(link@payload)
        },
    }
}

fn chance() -> bool {
    match try_allocate_one<u8>() {
        None => { false },
        Some(bundle) => {
            let OneBacking { allocation, raw } = bundle;
            deallocate(allocation, raw);
            true
        },
    }
}

fn run(c0: bool) -> u8 {
match try_allocate_one<Node>() { None => { u8(0) }, Some(g) => { let OneBacking { allocation, raw } = g; let ah = allocation; let sh = into_slot<Node>(raw); let d = lifetime_domain();
let head = loan_read(d) { |z| initialize(sh, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(1) }, z) };
match try_allocate_one<Node>() { None => { unit }, Some(g) => { let OneBacking { allocation, raw } = g; let a0 = allocation; let s0 = into_slot<Node>(raw);
let n0 = loan_read(d) { |z| initialize(s0, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(2) }, z) };
if (c0) { loan_read(d) { |z| insert_after(n0, head, z) } } else { unit };
loan_read(d) { |z| let v = next_payload(head, z); unit };
loan_read(d) { |z| remove(n0, z) };
let e0 = loan_exclusive_read(d) { |z| destroy(n0, z) }; deallocate(a0, erase_slot<Node>(e0));
unit }, };
let last = loan_read(d) { |z| next_payload(head, z) }; let eh = loan_exclusive_read(d) { |z| destroy(head, z) }; deallocate(ah, erase_slot<Node>(eh)); finalize_domain(d); if (c0) { u8(1) } else { u8(2) } }, }
}
fn main() -> unit { let r0 = run(chance()); let r1 = run(chance()); let r2 = run(chance()); let r3 = run(chance()); let r4 = run(chance()); let r5 = run(chance()); let r6 = run(chance()); let r7 = run(chance()); let r8 = run(chance()); let r9 = run(chance()); let r10 = run(chance()); let r11 = run(chance()); let r12 = run(chance()); let r13 = run(chance()); let r14 = run(chance()); let r15 = run(chance()); let r16 = run(chance()); let r17 = run(chance()); let r18 = run(chance()); let r19 = run(chance()); let r20 = run(chance()); let r21 = run(chance()); let r22 = run(chance()); let r23 = run(chance()); let r24 = run(chance()); let r25 = run(chance()); let r26 = run(chance()); let r27 = run(chance()); let r28 = run(chance()); let r29 = run(chance()); let r30 = run(chance()); let r31 = run(chance()); unit }
