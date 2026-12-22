sum Sig { Idle, Val(u8), Big(u8) }
fn run(r: ref<read,Sig>) -> u8 {
    loop (n = u8(0)) {
        match r {
            Idle => { break u8(9); },
            Val(p) => { let v = read(p); break v; },
            Big(p) => { if (n == u8(1)) { break n; } else { continue(u8(1)); } },
        }
    }
}
fn main() -> unit { let a = Sig::Idle; let b = Sig::Val(u8(5)); let c = Sig::Big(u8(6));
 let x = loan_read(a) { |w| run(w) }; assert(x == u8(9)); let y = loan_read(b) { |w| run(w) }; assert(y == u8(5));
 let z = loan_read(c) { |w| run(w) }; assert(z == u8(1)); unit }
