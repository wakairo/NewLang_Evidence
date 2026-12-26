// 代役：File（中を見ないCの型 winFile）。seek（h を読む）、last_error、set_last（lastErrno へ書く）、log_error（zPath を読む）は薄いC
struct File { last: u32, seeks: i32 }
fn seek(f: ref<write,File>, at: i64) -> i32 { read(f@seeks) }
fn last_error() -> u32 { u32(5) }
fn set_last(f: ref<write,File>, e: u32) -> unit { store(f@last, e) }
fn log_error(f: ref<read,File>, rc: i32, e: u32) -> unit { unit }
fn seek_file(f: ref<write,File>, at: i64) -> i32 {
    let rc = seek(f, at);
    if (rc != i32(0)) { let e = last_error(); set_last(f, e); log_error(f, rc, e) } else { unit };
    rc
}
fn main() -> unit { let f = File { last: u32(0), seeks: i32(7) }; let r = loan_write(f) { |x| seek_file(x, i64(3)) }; assert(r == i32(7)); unit }
