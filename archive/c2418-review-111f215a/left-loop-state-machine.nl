sum Sig { Idle, Val(u8), Big(u8) }
fn run(r: ref<write,Sig>) -> u8 {
    loop (n = u8(0)) {
        let snap = read(r); match snap {
            Idle => { let o = replace(r, Sig::Val(u8(3))); continue(u8(1)); },
            Val(_) => { let o = replace(r, Sig::Big(u8(3))); continue(u8(2)); },
            Big(_) => { break n; },
        }
    }
}
fn main() -> unit { let a = Sig::Idle; let x = loan_write(a) { |w| run(w) }; assert(x == u8(2));
  let y = match a { Idle => { u8(0) }, Val(p) => { u8(1) }, Big(p) => { p } }; assert(y == u8(3)); unit }
