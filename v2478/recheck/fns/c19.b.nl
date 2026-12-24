struct Progress { speeder_c: u32, keep_speed_ms: u32 }
struct Easy { progress: Progress, other: u32 }
fn pgrs_speedinit(data: ref<write,Easy>) -> unit { let p = data@progress; store(p@keep_speed_ms, u32(0)) }
fn pgrs_send_pause(data: ref<write,Easy>, enable: bool) -> unit {
    if (enable) { unit } else {
        let p = data@progress;
        store(p@speeder_c, u32(0));
        pgrs_speedinit(data)
    }
}
fn main() -> unit {
    let e = Easy { progress: Progress { speeder_c: u32(3), keep_speed_ms: u32(4) }, other: u32(9) };
    loan_write(e) { |d| pgrs_send_pause(d, true) };
    let kept = loan_read(e) { |d| let p = d@progress; read(p@speeder_c) };
    assert(kept == u32(3));
    loan_write(e) { |d| pgrs_send_pause(d, false) };
    let a = loan_read(e) { |d| let p = d@progress; read(p@speeder_c) };
    let b = loan_read(e) { |d| let p = d@progress; read(p@keep_speed_ms) };
    let c = e@other;
    assert(a == u32(0));
    assert(b == u32(0));
    assert(c == u32(9));
    unit
}
