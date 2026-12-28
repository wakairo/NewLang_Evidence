struct Staff { id: u32, dept: u16, salary: u32 }

fn comes_before(a: Staff, b: Staff) -> bool {
    if (a@dept == b@dept) { a@salary > b@salary } else { a@dept < b@dept }
}

fn insert(staff: span<write,Staff>, at: usize) -> unit {
    loop (i = at) {
        if (i > usize(0) && i < len(staff)) {
            let left = element(staff, i - usize(1));
            let right = element(staff, i);
            if (comes_before(read(right), read(left))) {
                swap(left, right);
                continue(i - usize(1));
            } else { break unit; }
        } else { break unit; }
    }
}

fn sort_staff(staff: span<write,Staff>) -> unit {
    loop (i = usize(1)) {
        if (i < len(staff)) {
            insert(staff, i);
            continue(i + usize(1));
        } else { break unit; }
    }
}

fn person(id: u32, dept: u16, salary: u32) -> Staff {
    Staff { id: id, dept: dept, salary: salary }
}

fn id_at(staff: span<read,Staff>, i: usize) -> u32 {
    if (i < len(staff)) {
        let one = element(staff, i);
        read(one@id)
    } else { u32(0) }
}

fn main() -> unit {
    let staff = Array<Staff,6>{
        person(u32(1), u16(20), u32(500)),
        person(u32(2), u16(10), u32(410)),
        person(u32(3), u16(20), u32(730)),
        person(u32(4), u16(10), u32(620)),
        person(u32(5), u16(30), u32(300)),
        person(u32(6), u16(10), u32(410))
    };
    loan_write(staff) { |w| sort_staff(array_span(w)) };
    let a = loan_read(staff) { |r| id_at(array_span(r), usize(0)) };
    let b = loan_read(staff) { |r| id_at(array_span(r), usize(1)) };
    let c = loan_read(staff) { |r| id_at(array_span(r), usize(2)) };
    let d = loan_read(staff) { |r| id_at(array_span(r), usize(3)) };
    let e = loan_read(staff) { |r| id_at(array_span(r), usize(5)) };
    assert(a == u32(4) && b == u32(2) && c == u32(6) && d == u32(3) && e == u32(5));
}
