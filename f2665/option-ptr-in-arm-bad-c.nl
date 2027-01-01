struct Letter { seal: u8 }
export(c) fn go(c: bool) -> u8 { match try_allocate_one<Letter>() { None => { u8(0) }, Some(g) => { let OneBacking { allocation: o, raw: w } = g; let p = into_slot<Letter>(w); let dd = lifetime_domain(); let r = loan_read(dd) { |s| initialize(p, Letter { seal: u8(1) }, s) }; let keep = Option<ptr<Letter>>::None; let e = loan_exclusive_read(dd) { |x| destroy(r, x) }; let w2 = erase_slot<Letter>(e); finalize_domain(dd); deallocate(o, w2); u8(1) }, } }
fn main() -> unit { unit }
