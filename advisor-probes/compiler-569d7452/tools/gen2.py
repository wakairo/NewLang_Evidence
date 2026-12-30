import re
exec(open('/tmp/p/gen.py').read().split("w('00_base'")[0].replace('/tmp/p/six/','/tmp/p/ctl/'))
arm=re.search(r'Sealed\(claim\) => \{.*?letter@seal\n        \},',base,re.S)[0]
body=arm.split('{',1)[1].rsplit('},',1)[0].strip()
T='struct Letter { seal: u8 }\nstruct Claim { root: ptr<Letter>, room: Allocation, rule: LifetimeDomain }\n'
END='fn end_claim(claim: Claim) -> u8 {\n    '+body+'\n}\n'
mk='''            let OneBacking { allocation: room, raw } = grant;
            let place = into_slot<Letter>(raw);
            let rule = lifetime_domain();
            let root = loan_read(rule) { |stable| initialize(place, Letter { seal: v }, stable) };
            RES
'''
op=lambda ty,none,res:'fn open_letter(v: u8) -> '+ty+' {\n    match try_allocate_one<Letter>() {\n        None => { '+none+' },\n        Some(grant) => {\n'+mk.replace('RES',res)+'        },\n    }\n}\n'
use='fn main() -> unit { match open_letter(u8(5)) { None => { unit }, Some(c) => { let n = end_claim(c); assert(n == u8(5)) }, } }\n'
w('a_open_returns_Option_Claim',T+END+op('Option<Claim>','Option<Claim>::None','Option<Claim>::Some(Claim { root: root, room: room, rule: rule })')+use)
g='fn fill(grant: OneBacking<Letter>, v: u8) -> Claim {\n'+mk.replace('RES','Claim { root: root, room: room, rule: rule }')+'}\n'
w('b_fill_returns_Claim',T+END+g+'fn main() -> unit { match try_allocate_one<Letter>() { None => { unit }, Some(grant) => { let c = fill(grant, u8(5)); let n = end_claim(c); assert(n == u8(5)) }, } }\n')
w('c_fill_returns_sum',T+'sum Cabinet { Vacant, Sealed(Claim), }\n'+END+g.replace('-> Claim','-> Cabinet').replace('Claim { root: root, room: room, rule: rule }','Cabinet::Sealed(Claim { root: root, room: room, rule: rule })')+'fn close_letter(c: Cabinet) -> u8 { match c { Vacant => { u8(0) }, Sealed(claim) => { end_claim(claim) }, } }\nfn main() -> unit { match try_allocate_one<Letter>() { None => { unit }, Some(grant) => { let c = fill(grant, u8(5)); let n = close_letter(c); assert(n == u8(5)) }, } }\n')
w('d_wrap',T+'sum Cabinet { Vacant, Sealed(Claim), }\n'+END+'fn wrap(claim: Claim) -> Cabinet { Cabinet::Sealed(claim) }\nfn close_letter(c: Cabinet) -> u8 { match c { Vacant => { u8(0) }, Sealed(claim) => { end_claim(claim) }, } }\nfn main() -> unit { match try_allocate_one<Letter>() { None => { unit }, Some(grant) => { let v = u8(5);\n'+mk.replace('RES','let c = wrap(Claim { root: root, room: room, rule: rule });')+' let n = close_letter(c); assert(n == u8(5)) }, } }\n')
H='struct Box { data: HeapArray<u8> }\n'
w('h_heap_three_variants',H+'sum S { Vacant, Sealed(Box), Broken(u8), }\nfn close(s: S) -> u8 { match s { Vacant => { u8(0) }, Broken(w) => { w }, Sealed(b) => { let Box { data } = b; release_heap(data); u8(1) }, } }\nfn main() -> unit { let a = close(S::Broken(u8(3))); assert(a == u8(3)) }\n')
