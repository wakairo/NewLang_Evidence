fn idle(v: u8) -> u8 { v }
struct QNode { qnext: Option<ptr<QNode>>, qpayload: u8, }
fn qrun(qk: usize, qx: u8) -> unit { let qhead = QNode { qnext: Option<ptr<QNode>>::None, qpayload: u8(1) }; loop (qi = usize(0)) { if (qi < qk) { if (qx == u8(3)) { let qt = QNode { qnext: Option<ptr<QNode>>::None, qpayload: u8(2) }; let qp = loan_read(qt) { |qr| ptr_from_ref(qr) }; let qold = loan_write(qhead@qnext) { |qr| replace(qr, Option<ptr<QNode>>::Some(qp)) }; break unit; } else { unit };continue(qi + usize(1)); } else { break unit; } }; let qseen = qhead@qnext; match qseen { None => { unit }, Some(qq) => { loan_read_ptr(qq) { |qr| unit } }, }; }
fn main() -> unit { qrun(usize(3), u8(1)); unit }
