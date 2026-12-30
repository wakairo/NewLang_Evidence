exec(open('/tmp/w/mkh.py').read().split("for d in pre:")[0])
D={'u1_unentered_arm_calls_function':'''fn main() -> unit {
    let c = Cabinet::Vacant;
    match c { Vacant => { unit }, Sealed(claim) => { let n = close_letter(Cabinet::Sealed(claim)); unit }, }
}''','u2_unentered_arm_direct_claim_function':'''fn finish(claim: Claim) -> u8 { close_letter(Cabinet::Sealed(claim)) }
fn main() -> unit {
    let c = Cabinet::Vacant;
    match c { Vacant => { unit }, Sealed(claim) => { let n = finish(claim); unit }, }
}''','u3_known_sealed_same_match':'''fn main() -> unit {
    match open_letter(u8(5)) { Vacant => { unit }, Sealed(own) => {
        let c = Cabinet::Sealed(own);
        match c { Vacant => { unit }, Sealed(claim) => { let n = close_letter(Cabinet::Sealed(claim)); unit }, }
    }, }
}'''}
for d in pre:
    for n,s in D.items(): open(f'/tmp/w/un/{d}/{n}.nl','w').write(pre[d]+s+'\n')
