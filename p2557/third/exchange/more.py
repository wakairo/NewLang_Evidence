exec(open("gen.py").read().split('if __name__')[0])
O="struct Out { t: Text, k: u32 }\nfn end_out(o: Out) -> unit { let Out { t, k } = o; end_text(t) }\n"
good={
 "nested field": H+O+"fn f(o: ref<write,Out>) -> unit { "+NEW%("2","release_heap(replace(o@t@data, big));")+" }\n",
 "nested ref": H+O+"fn f(o: ref<write,Out>) -> unit { let t = o@t; let ok = grow(t, usize(3)); }\n"+wrap("").replace("end_text(t)","let o = Out { t: t, k: u32(1) }; loan_write(o) { |w| f(w) }; let n = loan_read(o) { |r| let q = r@t; len(array_span(q@data)) }; assert(n == usize(3)); end_out(o)"),
 "in option": H+"fn f(o: Option<Text>) -> unit { match o { None => { unit }, Some(x) => { loan_write(x) { |w| let ok = grow(w, usize(3)); }; let n = loan_read(x) { |r| len(array_span(r@data)) }; assert(n == usize(3)); end_text(x) } } }\n"+wrap("").replace("end_text(t)","f(Option<Text>::Some(t))"),
 "temp before": F("let n = len(array_span(t@data)); "+NEW%("2",REP)+"; let m = len(array_span(t@data)); if (m == usize(8)) { unit } else { assert(m == usize(2)); };")+CALL,
 "none arm new": F("match try_heap_array<u8>(usize(2)) { None => { return unit; }, Some(big) => { "+REP+" } }; let n = len(array_span(t@data)); let s = array_span(t@data); store(element(s, usize(1)), u8(4)); let z = read(element(s, usize(1))); assert(z == u8(4));")+CALL,
 "values": F("{ let s = array_span(t@data); if (len(s) > usize(3)) { store(element(s, usize(3)), u8(5)); } else { unit } }; "+NEW%("4",REP)+"; let s = array_span(t@data); if (len(s) == usize(4)) { let z = read(element(s, usize(3))); assert(z == u8(0)); } else { unit };")+CALL,
 "grow if small": H+"fn need(t: ref<write,Text>, n: usize) -> bool { if (len(array_span(t@data)) >= n) { return true; } else { unit }; grow(t, n) }\nfn f(t: ref<write,Text>) -> unit { let ok = need(t, usize(20)); let s = array_span(t@data); if (ok) { let n = len(s); if (n > usize(19)) { store(element(s, usize(19)), u8(1)); } else { assert(false); } } else { unit } }\n"+CALL,
}
bad={
 "option span": (H+"fn g(t: ref<write,Text>, o: Option<span<read,u8>>) -> unit { let ok = grow(t, usize(1)); match o { None => { unit }, Some(s) => { let n = len(s); if (n > usize(0)) { let x = read(element(s, usize(0))); } else { unit } } } }\n"+wrap("loan_write(t) { |w| let r = loan_read(w) { |q| q }; };").replace("loan_write(t) { |w| let r = loan_read(w) { |q| q }; };","loan_write(t) { |w| g(w, Option<span<read,u8>>::Some(array_span(w@data))) };").replace("span<read","span<write"),U),
 "old value kept": (F("{ let s = array_span(t@data); if (len(s) > usize(3)) { store(element(s, usize(3)), u8(5)); } else { return unit; } }; let c = read(element(array_span(t@data), usize(3))); "+NEW%("4",REP)+"; let s = array_span(t@data); if (len(s) == usize(4)) { let z = read(element(s, usize(3))); let y = u8(9) / z; } else { unit };")+CALL,None),
}
with ThreadPoolExecutor(3) as p:
    for r in p.map(run,[(k,(v,True)) for k,v in good.items()]+list(bad.items())): print(*r,sep=" | ")
