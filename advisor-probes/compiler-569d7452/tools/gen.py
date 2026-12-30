import re
base=open('/tmp/m10/cycle25_m/oracle-v2/probes/letter_case.pank').read()
P='/tmp/p/six/'
def w(n,s): open(P+n+'.nl','w').write(s)
def rep(s,*prs):
    for a,b in prs:
        assert a in s,a
        s=s.replace(a,b)
    return s
w('00_base',base)
w('01_third_copy_variant',rep(base,('Sealed(Claim), }','Sealed(Claim), Broken(u8), }'),('Vacant => { u8(0) },','Vacant => { u8(0) },\n        Broken(why) => { why },')))
w('02_copy_field_in_owner',rep(base,('rule: LifetimeDomain }','rule: LifetimeDomain, tag: u32 }'),('let Claim { root, room, rule } = claim;','let Claim { root, room, rule, tag } = claim;'),('rule: first_rule })','rule: first_rule, tag: u32(1) })'),('rule: second_rule })','rule: second_rule, tag: u32(2) })')))
arm=re.search(r'Sealed\(claim\) => \{.*?letter@seal\n        \},',base,re.S)[0]
w('03_two_owner_variants',rep(base,('Sealed(Claim), }','Sealed(Claim), Retired(Claim), }'),(arm,arm+'\n        '+arm.replace('Sealed','Retired'))))
w('04_arm_order',rep(base,('Vacant => { u8(0) },\n        '+arm,arm+'\n        Vacant => { u8(0) },')))
w('05_relay',rep(base,('fn main()','fn pass(c: Cabinet) -> Cabinet { c }\n\nfn main()'),('close_letter(previous)','close_letter(pass(previous))'),('close_letter(first)','close_letter(pass(first))')))
w('06_helper_take',rep(base,('fn main()','fn take_letter(slot: ref<write,Cabinet>) -> Cabinet { replace(slot, Cabinet::Vacant) }\n\nfn main()'),('replace(w, Cabinet::Vacant)','take_letter(w)')))
w('07_close_option',rep(base,('-> u8 {\n    match displaced','-> Option<u8> {\n    match displaced'),('{ u8(0) }','{ Option<u8>::None }'),('letter@seal\n','Option<u8>::Some(letter@seal)\n'),('fn main()','fn v(o: Option<u8>) -> u8 { match o { None => { u8(0) }, Some(x) => { x }, } }\n\nfn main()'))
  .replace('= close_letter(previous)','= v(close_letter(previous))').replace('= close_letter(kept)','= v(close_letter(kept))').replace('= close_letter(cabinet)','= v(close_letter(cabinet))').replace('= close_letter(prior)','').replace('= close_letter(first)','= v(close_letter(first))').replace('= close_letter(second)','= v(close_letter(second))'))
w('08_work_function',rep(base,('fn main() -> unit {','fn work() -> unit {'))+'\nfn main() -> unit { work() }\n')
types=base[:base.index('fn put_letter')]; close=base[base.index('fn close_letter'):base.index('fn main()')]
opn='''fn open_letter(v: u8) -> Cabinet {
    match try_allocate_one<Letter>() {
        None => { Cabinet::Vacant },
        Some(grant) => {
            let OneBacking { allocation: room, raw } = grant;
            let place = into_slot<Letter>(raw);
            let rule = lifetime_domain();
            let root = loan_read(rule) { |stable| initialize(place, Letter { seal: v }, stable) };
            Cabinet::Sealed(Claim { root: root, room: room, rule: rule })
        },
    }
}

'''
w('09_open_function',types+close+opn+'fn main() -> unit {\n    let c = open_letter(u8(5));\n    let n = close_letter(c);\n    assert(n == u8(5) || n == u8(0))\n}\n')
w('10_open_exchange',types+close+opn+'''fn main() -> unit {
    let cabinet = open_letter(u8(5));
    let fresh = open_letter(u8(9));
    let old = loan_write(cabinet) { |w| replace(w, fresh) };
    let a = close_letter(old);
    let b = close_letter(cabinet);
    assert(a == u8(5) || a == u8(0));
    assert(b == u8(9) || b == u8(0))
}
''')
stored='''sum Stored { Done, Refused(Claim), }

fn try_put(claim: Claim, full: bool) -> Stored {
    if (full) { Stored::Refused(claim) } else {
        let gone = close_letter(Cabinet::Sealed(claim));
        Stored::Done
    }
}

'''
one='''fn main() -> unit {
    match try_allocate_one<Letter>() {
        None => { unit },
        Some(grant) => {
            let OneBacking { allocation: room, raw } = grant;
            let place = into_slot<Letter>(raw);
            let rule = lifetime_domain();
            let root = loan_read(rule) { |stable| initialize(place, Letter { seal: u8(5) }, stable) };
            let claim = Claim { root: root, room: room, rule: rule };
BODY
        },
    }
}
'''
w('11_refused_gives_back',types+close+stored+one.replace('BODY','''            match try_put(claim, true) {
                Done => { unit },
                Refused(back) => { let n = close_letter(Cabinet::Sealed(back)); assert(n == u8(5)) },
            }'''))
w('12_refused_plain_close',types+close+'sum Stored { Done(u8), Refused(Claim), }\nfn try_put(claim: Claim, full: bool) -> Stored {\n    if (full) { Stored::Refused(claim) } else { Stored::Done(close_letter(Cabinet::Sealed(claim))) }\n}\n'+one.replace('BODY','''            match try_put(claim, false) {
                Done(n) => { assert(n == u8(5)) },
                Refused(back) => { let n = close_letter(Cabinet::Sealed(back)); assert(n == u8(5)) },
            }'''))
w('13_refused_by_value_flag',types+close+'sum Stored { Done(u8), Refused(Claim), }\nfn try_put(claim: Claim, full: bool) -> Stored {\n    if (full) { Stored::Refused(claim) } else { Stored::Done(close_letter(Cabinet::Sealed(claim))) }\n}\nfn work(full: bool) -> unit '+one.replace('fn main() -> unit ','').replace('BODY','''            match try_put(claim, full) {
                Done(n) => { assert(n == u8(5)) },
                Refused(back) => { let n = close_letter(Cabinet::Sealed(back)); assert(n == u8(5)) },
            }''')+'fn main() -> unit { work(true); work(false) }\n')
w('14_close_claim_direct',types+'fn end_claim(claim: Claim) -> u8 {\n    '+arm.split('{',1)[1].rsplit('},',1)[0].strip()+'\n}\n'+one.replace('BODY','            let n = end_claim(claim); assert(n == u8(5))'))
w('15_close_calls_end',types+'fn end_claim(claim: Claim) -> u8 {\n    '+arm.split('{',1)[1].rsplit('},',1)[0].strip()+'\n}\nfn close_letter(c: Cabinet) -> u8 { match c { Vacant => { u8(0) }, Sealed(claim) => { end_claim(claim) }, } }\n'+one.replace('BODY','            let n = close_letter(Cabinet::Sealed(claim)); assert(n == u8(5))'))
w('16_if_select',types+close+'fn work(keep: bool) -> unit '+one.replace('fn main() -> unit ','').replace('BODY','''            let c = Cabinet::Sealed(claim);
            let n = if (keep) { close_letter(c) } else { close_letter(c) };
            assert(n == u8(5))''')+'fn main() -> unit { work(true) }\n')
# wrong ones
w('90_BAD_drop_old',rep(base,('let prior = close_letter(first);\n                    assert(prior == u8(5));','')))
w('91_BAD_mixed',rep(base,('root: second_root, room: second_room','root: second_root, room: second_room')).replace('Claim { root: first_root, room: first_room, rule: first_rule }','Claim { root: first_root, room: first_room, rule: first_rule }').replace('let prior = close_letter(first);','let prior = close_letter(first); let again = close_letter(first);'))
w('92_BAD_no_dealloc',rep(base,('deallocate(room, all);\n','')))
