src=open('/tmp/w75/tests/p2469/selected_link.nl').read()
def r(s,a,b):
    assert s.count(a)==1,(a,s.count(a)); return s.replace(a,b)
O=src[src.index("                    let observed ="):src.index("                    let empty = loan_exclusive_read(shared) { |z| destroy(right")]
def w(n,body,dr=None,extra=None):
    s=r(src,O,body)
    if extra: s=extra(s)
    open(f'/tmp/c8/w/{n}.nl','w').write(s)
def wr(st): return """                    loan_read(shared) { |stable|
                        match link {
                            None => { unit },
                            Some(target) => {
                                let node = ref_from_ptr(write, target, stable);
                                %s
                                unit
                            },
                        }
                    };
"""%st
def rd(p,follow): return """                    let seen%s = loan_read(shared) { |stable|
                        let from = ref_from_ptr(read, %s, stable);
                        %s
                    };
"""%(p,p,follow)
amt="read(from@amount)"
# good: write amount then check each
w('ok_amount',wr("store(node@amount, u8(5));")+rd('left',amt)+rd('right',amt)+"                    let wantseenleft = if (pick) { u8(5) } else { u8(61) };\n                    assert(seenleft == wantseenleft);\n                    let wantseenright = if (pick) { u8(173) } else { u8(5) };\n                    assert(seenright == wantseenright);\n")
# must fail at runtime (assert) not be folded: claims left is always 5 
w('fold_left',wr("store(node@amount, u8(5));")+rd('left',amt)+"                    if (seenleft == u8(5)) { unit } else { unit };\n")
nx="""match read(from@next) {
                            None => { u8(7) },
                            Some(q) => { let t = ref_from_ptr(read, q, stable); read(t@amount) },
                        }"""
# write None in next through target; right.next may still be left. read -> ok while left live
w('ok_none',wr("store(node@next, Option<ptr<Record>>::None);")+rd('right',nx)+"                    let wantseenright = if (pick) { u8(61) } else { u8(7) };\n                    assert(seenright == wantseenright);\n")
kill="                    let e0 = loan_exclusive_read(shared) { |z| destroy(left, z) };\n                    deallocate(left_allocation, erase_slot<Record>(e0));\n"
cleanup="""            let empty = loan_exclusive_read(shared) { |z| destroy(left, z) };
            deallocate(left_allocation, erase_slot<Record>(empty));
            unit
        },
    };
    finalize"""
def ex(s):
    s=r(s,cleanup,"            unit\n        },\n    };\n    finalize")
    return r(s,"None => { unit },\n                Some(second)","None => { let e1 = loan_exclusive_read(shared) { |z| destroy(left, z) }; deallocate(left_allocation, erase_slot<Record>(e1)); unit },\n                Some(second)")
w('BAD_none_dead',wr("store(node@next, Option<ptr<Record>>::None);")+kill+rd('right',nx),extra=ex)
# control: direct right.next = None then safe
w('ok_direct_dead',"""                    loan_read(shared) { |stable| let node = ref_from_ptr(write, right, stable); store(node@next, Option<ptr<Record>>::None); unit };
"""+kill+rd('right',nx)+"                    assert(seenright == u8(7));\n",extra=ex)
# write link to left into target, then kill left, read right
w('BAD_some_dead',"""                    loan_read(shared) { |stable| let node = ref_from_ptr(write, right, stable); store(node@next, Option<ptr<Record>>::None); unit };
"""+wr("store(node@next, Option<ptr<Record>>::Some(left));")+kill+rd('right',nx),extra=ex)
w('BAD_deref_target_dead',wr("store(node@amount, u8(5));")+kill+wr("store(node@amount, u8(6));").replace("match link","match link"),extra=ex)

w('fold_left2',wr("store(node@amount, u8(5));")+rd('left',amt)+"                    let ok = seenleft == u8(5);\n                    assert(ok == pick);\n")
w('LIE_left5',wr("store(node@amount, u8(5));")+rd('left',amt)+"                    assert(seenleft == u8(5));\n")
