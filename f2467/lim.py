from lib import *
exec(open('t3.py').read().split("for total")[0].replace("from lib import *",""))
C={}
EN="finalize_domain(life)\n"
C['lim-two-grants-pick']="""fn main() -> unit {
 let x = try_allocate_one<u8>(); let y = try_allocate_one<u8>();
 match x { None => { unit }, Some(g) => { let OneBacking { allocation, raw } = g; deallocate(allocation, raw) }, };
 match y { None => { unit }, Some(g) => { let OneBacking { allocation, raw } = g; deallocate(allocation, raw) }, }
}
"""
C['lim-borrowed-domain-forward']=prog("fn inner(l: ref<read,LifetimeDomain>, p: ptr<Node>) -> u32 { key(p, l) }\nfn outer(l: ref<read,LifetimeDomain>, p: ptr<Node>) -> u32 { inner(l, p) }\n","let v = loan_read(life) { |s| outer(s, a) }; assert(v == u32(1));\n"+end('a')+end('b')+EN)
C['lim-domain-param-loan-forward']=prog("fn use1(l: LifetimeDomain, p: ptr<Node>) -> LifetimeDomain { let v = loan_read(l) { |s| key(p, s) }; assert(v == u32(1)); l }\n","let l2 = use1(life, a);\n"+end('a','l2')+end('b','l2')+"finalize_domain(l2)\n")
go(C)
