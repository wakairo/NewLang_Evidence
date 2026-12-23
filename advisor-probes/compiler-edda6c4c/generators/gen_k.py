import sys, pathlib
out = pathlib.Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)

def node(mid="", x="", dom=True):
    n = lambda s: s + x
    d = n("d") if dom else "d0"
    return (f"let OneBacking {{ allocation, raw }} = g; let {n('a')} = allocation; let {n('s')} = into_slot<u8>(raw); "
        + (f"let {d} = lifetime_domain(); " if dom else "")
        + f"let {n('p')} = loan_read({d}) {{ |z| initialize({n('s')}, u8(4), z) }}; "
        f"let {n('v')} = loan_read({d}) {{ |z| let r = ref_from_ptr(read, {n('p')}, z); read(r) }}; {mid} "
        f"let {n('e')} = loan_exclusive_read({d}) {{ |z| destroy({n('p')}, z) }}; let {n('k')} = erase_slot<u8>({n('e')}); "
        + (f"finalize_domain({d}); " if dom else "") + f"deallocate({n('a')}, {n('k')});")

def m(none="unit", mid="", some="unit", **kw):
    return f"match try_allocate_one<u8>() {{ None => {{ {none} }}, Some(g) => {{ {node(mid, **kw)} {some} }}, }}"

def loop(body, tail="", params="i = usize(0)", cond="i < n", other="break unit;"):
    return f"loop ({params}) {{ if ({cond}) {{ {body} {tail} }} else {{ {other} }} }}"

NEXT = "continue(i + usize(1));"
both = loop(m(NEXT, "", NEXT)) + ";"
stmt = loop(m() + ";", NEXT) + ";"
SIMPLE = "fn main() -> unit { f(usize(0)); f(usize(1)); f(usize(3)); unit }"
S = "sum S { A, B(u8) }\n"
T = "struct T { a: u8, b: usize }\n"

def scal(body, acc="write"):
    return f"fn f(n: usize, o: ref<{acc},u8>) -> unit {{ {body} unit }}\nfn main() -> unit {{ let q = u8(0); loan_{acc}(q) {{ |r| f(usize(3), r) }}; let w = q; unit }}"

P = {
"01_cont_both": f"fn f(n: usize) -> unit {{ {both} unit }}\n{SIMPLE}",
"02_break_none": f"fn f(n: usize) -> unit {{ {loop(m('break unit;', '', NEXT))}; unit }}\n{SIMPLE}",
"03_ref_scalar_arms": scal(loop(m("store(o, u8(9)); " + NEXT, "store(o, v);", NEXT)) + ";"),
"04_ref_array": f"fn f(n: usize, o: ref<write,Array<u8,3>>) -> unit {{ {loop(m('unit', 'store(element(array_span(o), i), v);') + ';', NEXT, cond='i < usize(3)')}; unit }}\nfn main() -> unit {{ let q = Array<u8,3>{{u8(0),u8(0),u8(0)}}; loan_write(q) {{ |r| f(usize(3), r) }}; unit }}",
"05_ref_scalar_stmt": scal(loop(m("unit", "store(o, v);") + ";", NEXT) + ";"),
"06_ref_unused": scal(stmt),
"07_ref_read": scal(loop(m("unit", "let y = read(o);") + ";", NEXT) + ";", "read"),
"08_ref_struct": f"{T}fn f(n: usize, o: ref<write,T>) -> unit {{ {loop(m('unit', 'store(o, T {{ a: v, b: i }});'.replace('{{','{').replace('}}','}')) + ';', NEXT)}; unit }}\nfn main() -> unit {{ let q = T {{ a: u8(0), b: usize(0) }}; loan_write(q) {{ |r| f(usize(3), r) }}; unit }}",
"09_carry_arms": f"fn f(n: usize) -> u8 {{ {loop(m('continue(i + usize(1), t);', '', 'continue(i + usize(1), v);'), params='i = usize(0), t = u8(0)', other='break t;')} }}\nfn main() -> unit {{ let a = f(usize(3)); assert(a == u8(4)); unit }}",
"10_carry_struct": f"{T}fn f(n: usize) -> u8 {{ let z = {loop(m('continue(i + usize(1), t);', '', 'continue(i + usize(1), T { a: v, b: i });'), params='i = usize(0), t = T { a: u8(0), b: usize(0) }', other='break t;')}; z@a }}\nfn main() -> unit {{ let a = f(usize(3)); assert(a == u8(4)); unit }}",
"11_main_direct": f"fn main() -> unit {{ let n = usize(3); {both} unit }}",
"12_two_loops": f"fn f(n: usize) -> unit {{ {both} {both} unit }}\n{SIMPLE}",
"13_return": f"fn f(n: usize) -> unit {{ {loop(m(NEXT, '', NEXT), other='return unit;')} }}\n{SIMPLE}",
"14_ret_before": f"fn f(n: usize) -> unit {{ {m('return unit;')}; {both} unit }}\n{SIMPLE}",
"15_outer_node_ret": f"fn f(n: usize) -> unit {{ {m('return unit;', both, 'unit', x='2')}; unit }}\n{SIMPLE}",
"16_outer_node": f"fn f(n: usize) -> unit {{ {m('unit', both, 'unit', x='2')}; unit }}\n{SIMPLE}",
"17_in_scalar_loan": f"fn f(n: usize) -> unit {{ let q = u8(3); loan_read(q) {{ |r| {both} unit }}; unit }}\n{SIMPLE}",
"18_opt_param": f"fn f(n: usize, o: Option<u8>) -> unit {{ {both} unit }}\nfn main() -> unit {{ let q = Option<u8>::Some(u8(1)); f(usize(3), q); unit }}",
"19_borrow_match": f"{S}fn f(n: usize) -> unit {{ let w = S::B(u8(3)); loan_read(w) {{ |r| match r {{ A => {{ unit }}, B(x) => {{ {both} unit }}, }} }}; unit }}\n{SIMPLE}",
"20_borrow_match_w": f"{S}fn f(n: usize) -> unit {{ let w = S::B(u8(3)); loan_write(w) {{ |r| match r {{ A => {{ unit }}, B(x) => {{ {loop(m('unit','store(x, v);') + ';', NEXT)}; unit }}, }} }}; unit }}\n{SIMPLE}",
"21_shared_outer_domain": f"fn f(n: usize) -> unit {{ let d0 = lifetime_domain(); {loop(m(NEXT, '', NEXT, dom=False))}; finalize_domain(d0); unit }}\n{SIMPLE}",
"22_value_match": f"{S}fn f(n: usize, w: S) -> unit {{ match w {{ A => {{ {both} unit }}, B(x) => {{ {both} unit }}, }}; unit }}\nfn main() -> unit {{ f(usize(3), S::A); f(usize(3), S::B(u8(1))); unit }}",
"23_two_live_in_body": f"fn f(n: usize) -> unit {{ {loop(m('unit', m('unit','','unit',x='2') + ';') + ';', NEXT)}; unit }}\n{SIMPLE}",
"24_ref_calls_helper": f"fn put(o: ref<write,u8>, v: u8) -> unit {{ store(o, v); unit }}\n" + scal(loop(m("unit", "put(o, v);") + ";", NEXT) + ";"),
"25_ref_plus_outer_domain": scal("let d0 = lifetime_domain(); " + loop(m("unit", "store(o, v);", dom=False) + ";", NEXT) + "; finalize_domain(d0);"),
"26_ref_outer_node": scal(m("unit", loop(m("unit", "store(o, v);") + ";", NEXT) + ";", x="2") + ";"),
"27_span_outer": f"fn f(n: usize, o: ref<write,Array<u8,3>>) -> unit {{ let t = array_span(o); {loop(m('unit', 'store(element(t, i), v);') + ';', NEXT, cond='i < usize(3)')}; unit }}\nfn main() -> unit {{ let q = Array<u8,3>{{u8(0),u8(0),u8(0)}}; loan_write(q) {{ |r| f(usize(3), r) }}; unit }}",
"28_node_ref_loop": f"fn f(n: usize) -> unit {{ {m('unit', 'loan_read(d2) { |z| let r9 = ref_from_ptr(write, p2, z); ' + loop(m('unit','store(r9, v);') + ';', NEXT) + '; unit };', x='2')}; unit }}\n{SIMPLE}",
"29_node_write_in_loop": f"fn f(n: usize) -> unit {{ {m('unit', loop(m('unit','loan_read(d2) { |z| let r9 = ref_from_ptr(write, p2, z); store(r9, v) };') + ';', NEXT) + ';', x='2')}; unit }}\n{SIMPLE}",
"30_node_read_in_loop": f"fn f(n: usize) -> unit {{ {m('unit', loop('let y = loan_read(d2) { |z| let r9 = ref_from_ptr(read, p2, z); read(r9) };', NEXT) + ';', x='2')}; unit }}\n{SIMPLE}",
"31_node_write_noalloc": f"fn f(n: usize) -> unit {{ {m('unit', loop('loan_read(d2) { |z| let r9 = ref_from_ptr(write, p2, z); store(r9, u8(7)) };', NEXT) + ';', x='2')}; unit }}\n{SIMPLE}",
"32_arm_accum_u16": f"fn f(n: usize) -> unit {{ let c = usize(0); {loop(m('unit', 'loan_write(c) { |r| store(r, i) };') + ';', NEXT)}; unit }}\n{SIMPLE}",
}
for name, text in P.items():
    (out / (name + ".nl")).write_text(text + "\n")
