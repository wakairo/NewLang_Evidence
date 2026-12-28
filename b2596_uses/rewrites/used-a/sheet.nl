fn no_more(sheet: ref<write,Sheet>, p: ref<write,Pending>, behind: bool, depth: usize) -> bool {
    if (!behind || depth != usize(0)) { return false; } else { unit };
    settle(sheet, p, u8(0))
}
fn sign(sheet: ref<write,Sheet>, p: ref<write,Pending>, behind: bool, mark: u8) -> bool {
    if (!behind) { return mark == u8(45) && hold(p, u8(110)); } else { unit };
    if (!settle(sheet, p, strength(mark))) { return false; } else { unit };
    hold(p, mark)
}
fn compile(s: span<read,u8>, sheet: ref<write,Sheet>, p: ref<write,Pending>) -> bool {
    store(p@count, usize(0));
    let next = usize(0);
    loan_write(next) { |n|
        loop (behind = false, depth = usize(0)) {
            let t = token(s, skip_blanks(s, read(n)), n);
            match t {
                End => { break no_more(sheet, p, behind, depth); },
                Operator(mark) => { if (sign(sheet, p, behind, mark)) { continue(false, depth); } else { break false; } },
                Close => {
                    if (!behind || depth == usize(0)) { break false; } else { unit };
                    if (!settle(sheet, p, u8(0))) { break false; } else { unit };
                    forget(p);
                    continue(true, depth - usize(1));
                },
                Open => {
                    if (behind || depth >= usize(1000)) { break false; } else { unit };
                    if (!hold(p, u8(40))) { break false; } else { unit };
                    continue(false, depth + usize(1));
                },
                Number(value) => {
                    if (behind) { break false; } else { unit };
                    if (emit(sheet, Code { what: u8(0), a: value, b: usize(0) })) { continue(true, depth); } else { break false; }
                },
                Place(cell) => {
                    if (behind || cell >= usize(240)) { break false; } else { unit };
                    if (emit(sheet, Code { what: u8(1), a: i64(cell), b: usize(0) })) { continue(true, depth); } else { break false; }
                },
                Function(f) => {
                    if (behind) { break false; } else { unit };
                    if (range(s, f, sheet, n)) { continue(true, depth); } else { break false; }
                },
                Colon => { break false; }, Unknown => { break false; },
            }
        }
    }
}
