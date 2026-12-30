import os
P='/tmp/ev/advisor-probes/compiler-c7881021/'
pre={d:(lambda s:s[:s.index('fn main()')])(open(P+d+'/00_base.nl').read()) for d in('own','heap')}
ok='assert(n == u8(5) || n == u8(0))'
D={}
D['h01_three_close_middle_first']='''fn main() -> unit {
    let a = open_letter(u8(1)); let b = open_letter(u8(2)); let c = open_letter(u8(3));
    let y = close_letter(b); let x = close_letter(a); let z = close_letter(c);
    assert(x <= u8(3)); assert(y <= u8(3)); assert(z <= u8(3))
}'''
D['h02_struct_of_two']='''struct Desk { left: Cabinet, right: Cabinet }
fn main() -> unit {
    let desk = Desk { left: open_letter(u8(1)), right: open_letter(u8(2)) };
    let Desk { left, right } = desk;
    let x = close_letter(left); let y = close_letter(right);
    assert(x <= u8(2)); assert(y <= u8(2))
}'''
D['h03_struct_result']='''struct Desk { left: Cabinet, right: Cabinet }
fn open_desk(v: u8) -> Desk { let l = open_letter(v); let r = open_letter(v); Desk { left: l, right: r } }
fn close_desk(desk: Desk) -> unit { let Desk { left, right } = desk; let x = close_letter(left); let y = close_letter(right); unit }
fn main() -> unit { let d = open_desk(u8(4)); close_desk(d) }'''
D['h04_retry_once']='''fn open_twice(v: u8) -> Cabinet {
    match open_letter(v) { Vacant => { open_letter(v) }, Sealed(claim) => { Cabinet::Sealed(claim) }, }
}
fn main() -> unit { let c = open_twice(u8(5)); let n = close_letter(c); OK }'''
D['h05_loop_replaces_owner']='''fn main() -> unit {
    let last = loop (c = open_letter(u8(5)), i = u8(0)) {
        if (i < u8(3)) { let n = close_letter(c); continue(open_letter(u8(5)), i + u8(1)); } else { break c; };
    };
    let n = close_letter(last); OK
}'''
D['h06_loop_return_on_failure']='''fn fill(n: u8) -> bool {
    let z = loop (i = u8(0)) {
        if (i < n) {
            match open_letter(i) {
                Vacant => { return false; },
                Sealed(claim) => { let v = close_letter(Cabinet::Sealed(claim)); continue(i + u8(1)); },
            }
        } else { break u8(0); }
    };
    true
}
fn main() -> unit { let r = fill(u8(3)); unit }'''
D['h07_two_failure_kinds']='''sum Outcome { NoRoom, Rejected(u8), Opened(Claim), }
fn request(v: u8) -> Outcome {
    if (v > u8(9)) { return Outcome::Rejected(v); } else { unit };
    match open_letter(v) { Vacant => { Outcome::NoRoom }, Sealed(claim) => { Outcome::Opened(claim) }, }
}
fn main() -> unit {
    match request(u8(5)) {
        NoRoom => { unit }, Rejected(why) => { assert(why > u8(9)) },
        Opened(claim) => { let n = close_letter(Cabinet::Sealed(claim)); OK },
    }
}'''
D['h08_all_or_nothing_pair']='''struct Both { first: Claim, second: Claim }
sum Pair { Neither, Ready(Both), }
fn open_both(v: u8) -> Pair {
    match open_letter(v) {
        Vacant => { Pair::Neither },
        Sealed(a) => {
            match open_letter(v) {
                Vacant => { let n = close_letter(Cabinet::Sealed(a)); Pair::Neither },
                Sealed(b) => { Pair::Ready(Both { first: a, second: b }) },
            }
        },
    }
}
fn main() -> unit {
    match open_both(u8(5)) {
        Neither => { unit },
        Ready(both) => { let Both { first, second } = both; let x = close_letter(Cabinet::Sealed(first)); let y = close_letter(Cabinet::Sealed(second)); unit },
    }
}'''
D['h09_choose_one_close_other']='''fn choose(a: Cabinet, b: Cabinet, first: bool) -> Cabinet {
    if (first) { let n = close_letter(b); a } else { let n = close_letter(a); b }
}
fn main() -> unit {
    let a = open_letter(u8(5)); let b = open_letter(u8(5)); let c = choose(a, b, true);
    let n = close_letter(c); OK
}'''
D['h10_first_available']='''fn either(a: Cabinet, b: Cabinet) -> Cabinet {
    match a { Vacant => { b }, Sealed(claim) => { let n = close_letter(b); Cabinet::Sealed(claim) }, }
}
fn main() -> unit {
    let a = open_letter(u8(5)); let b = open_letter(u8(5)); let c = either(a, b); let n = close_letter(c); OK
}'''
D['h11_option_result']='''fn obtain(v: u8) -> Option<Claim> {
    match open_letter(v) { Vacant => { None }, Sealed(claim) => { Some(claim) }, }
}
fn main() -> unit {
    match obtain(u8(5)) { None => { unit }, Some(claim) => { let n = close_letter(Cabinet::Sealed(claim)); OK }, }
}'''
D['h12_nested_match_two']='''fn main() -> unit {
    match open_letter(u8(5)) {
        Vacant => { unit },
        Sealed(a) => {
            match open_letter(u8(6)) {
                Vacant => { let n = close_letter(Cabinet::Sealed(a)); unit },
                Sealed(b) => { let m = close_letter(Cabinet::Sealed(b)); let n = close_letter(Cabinet::Sealed(a)); unit },
            }
        },
    }
}'''
D['h13_recursive_nesting']='''fn deep(n: u8) -> u8 {
    if (n == u8(0)) { u8(0) } else { let c = open_letter(u8(5)); let r = deep(n - u8(1)); let v = close_letter(c); r }
}
fn main() -> unit { let r = deep(u8(3)); unit }'''
D['h14_status_beside_owner']='''struct Reply { status: u8, body: Cabinet }
fn serve(v: u8) -> Reply {
    match open_letter(v) {
        Vacant => { Reply { status: u8(50), body: Cabinet::Vacant } },
        Sealed(claim) => { Reply { status: u8(20), body: Cabinet::Sealed(claim) } },
    }
}
fn main() -> unit { let Reply { status, body } = serve(u8(5)); let n = close_letter(body); OK }'''
D['h15_state_step']='''fn step(c: Cabinet, open: bool) -> Cabinet {
    match c {
        Vacant => { if (open) { open_letter(u8(5)) } else { Cabinet::Vacant } },
        Sealed(claim) => { if (open) { Cabinet::Sealed(claim) } else { let n = close_letter(Cabinet::Sealed(claim)); Cabinet::Vacant } },
    }
}
fn main() -> unit {
    let a = step(Cabinet::Vacant, true); let b = step(a, true); let c = step(b, false); let n = close_letter(c); OK
}'''
D['h16_state_step_in_loop']=D['h15_state_step'][:D['h15_state_step'].index('fn main')]+'''fn main() -> unit {
    let last = loop (c = Cabinet::Vacant, i = u8(0)) {
        if (i < u8(4)) { continue(step(c, i < u8(2)), i + u8(1)); } else { break c; };
    };
    let n = close_letter(last); OK
}'''
D['h17_loop_break_on_failure']='''fn main() -> unit {
    let done = loop (i = u8(0)) {
        if (i < u8(3)) {
            match open_letter(i) {
                Vacant => { break i; },
                Sealed(claim) => { let v = close_letter(Cabinet::Sealed(claim)); continue(i + u8(1)); },
            }
        } else { break i; };
    };
    assert(done <= u8(3))
}'''
D['h18_open_if_flag_then_close_later']='''fn run(want: bool) -> u8 {
    let c = if (want) { open_letter(u8(5)) } else { Cabinet::Vacant };
    let d = open_letter(u8(5));
    let n = close_letter(c); let m = close_letter(d); n
}
fn main() -> unit { let n = run(true); let m = run(false); unit }'''
D['m1_two_params_close_both']='''fn close_two(a: Cabinet, b: Cabinet) -> u8 { let x = close_letter(a); let y = close_letter(b); x }
fn main() -> unit { let a = open_letter(u8(5)); let b = open_letter(u8(5)); let n = close_two(a, b); OK }'''
D['m2_match_makes_or_keeps_inline']='''fn main() -> unit {
    let c = match open_letter(u8(5)) { Vacant => { open_letter(u8(5)) }, Sealed(claim) => { Cabinet::Sealed(claim) }, };
    let n = close_letter(c); OK
}'''
D['m3_rewrap_relay']='''fn relay(c: Cabinet) -> Cabinet { match c { Vacant => { Cabinet::Vacant }, Sealed(claim) => { Cabinet::Sealed(claim) }, } }
fn main() -> unit { let c = relay(open_letter(u8(5))); let n = close_letter(c); OK }'''
D['m4_convert_sum']='''sum Other { Empty, Full(Claim), }
fn convert(c: Cabinet) -> Other { match c { Vacant => { Other::Empty }, Sealed(claim) => { Other::Full(claim) }, } }
fn main() -> unit { match convert(open_letter(u8(5))) { Empty => { unit }, Full(claim) => { let n = close_letter(Cabinet::Sealed(claim)); OK }, } }'''
D['b01_BAD_pair_leak']=D['h08_all_or_nothing_pair'].replace('let n = close_letter(Cabinet::Sealed(a)); Pair::Neither','Pair::Neither')
D['b02_BAD_choose_drop']=D['h09_choose_one_close_other'].replace('let n = close_letter(b); a','a')
D['b03_BAD_either_drop']=D['h10_first_available'].replace('let n = close_letter(b); ','')
D['b04_BAD_loop_leak']=D['h06_loop_return_on_failure'].replace('let v = close_letter(Cabinet::Sealed(claim)); ','')
D['b05_BAD_step_leak']=D['h15_state_step'].replace('let n = close_letter(Cabinet::Sealed(claim)); ','')
for d in pre:
    os.makedirs('/tmp/w/h/'+d,exist_ok=True)
    for n,s in D.items(): open(f'/tmp/w/h/{d}/{n}.nl','w').write(pre[d]+s.replace('OK',ok)+'\n')
