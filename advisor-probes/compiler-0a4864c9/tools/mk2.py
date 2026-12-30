exec(open('/tmp/w/mkh.py').read().split("for d in pre:")[0])
D={}
D['p1_two_kinds_direct']='''sum Outcome { NoRoom, Rejected(u8), Opened(Claim), }
fn request(v: u8) -> Outcome {
    match open_letter(v) { Vacant => { Outcome::NoRoom }, Sealed(claim) => { Outcome::Opened(claim) }, }
}
fn main() -> unit { match request(u8(5)) { NoRoom => { unit }, Rejected(why) => { unit }, Opened(claim) => { let n = close_letter(Cabinet::Sealed(claim)); OK }, } }'''
D['p2_return_err_in_loop']='''fn main() -> unit {
    let z = loop (i = u8(0)) {
        if (i < u8(3)) {
            let c = open_letter(i);
            match c { Vacant => { break u8(1); }, Sealed(claim) => { let v = close_letter(Cabinet::Sealed(claim)); continue(i + u8(1)); }, }
        } else { break u8(0); }
    };
    unit
}'''
D['p3_loop_match_scalar']='''fn main() -> unit {
    let z = loop (i = u8(0)) {
        if (i < u8(3)) {
            let ok = match open_letter(i) { Vacant => { false }, Sealed(claim) => { let v = close_letter(Cabinet::Sealed(claim)); true }, };
            if (ok) { continue(i + u8(1)); } else { break u8(1); }
        } else { break u8(0); }
    };
    unit
}'''
D['p4_close_two_owner_known']='''fn close_two(a: Cabinet, b: Cabinet) -> u8 { let x = close_letter(a); let y = close_letter(b); y }
fn main() -> unit { let a = open_letter(u8(5)); let n = close_two(Cabinet::Vacant, a); OK }'''
D['p5_two_params_one_copy_each']='''fn close_tagged(a: Cabinet, t: u8, u: u8) -> u8 { let x = close_letter(a); if (t < u) { t } else { u } }
fn main() -> unit { let a = open_letter(u8(5)); let n = close_tagged(a, u8(5), u8(6)); OK }'''
import os
for d in pre:
    for n,s in D.items(): open(f'/tmp/w/ho/{d}/{n}.nl','w').write(pre[d]+s.replace('OK',ok)+'\n')
