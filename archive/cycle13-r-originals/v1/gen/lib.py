import textwrap
def d(s): return textwrap.dedent(s).strip('\n')+'\n'
def arr(t,vals):
    vals=list(vals)
    return f"Array<{t},{len(vals)}>{{"+", ".join(f"{t}({v})" for v in vals)+"}"
def peek(var,t_idx,out):
    return f"    let {out} = loan_read({var}) {{ |r| let s = array_span(r); read(element(s, usize({t_idx}))) }};\n"
def expect_elems(var,t,vals):
    s=""
    for i,v in enumerate(vals):
        s+=peek(var,i,f"{var}{i}")+f"    assert({var}{i} == {t}({v}));\n"
    return s
def is_true(v): return f"    assert({v});\n"
def is_false(v): return f"    let {v}_n = if ({v}) {{ u8(1) }} else {{ u8(0) }};\n    assert({v}_n == u8(0));\n"
def main(body): return "fn main() -> unit {\n"+body+"    unit\n}\n"
