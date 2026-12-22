"""A helper takes two write refs of Arrays and writes one of them. Formals and actuals are
permuted together, so the meaning does not change. usage: arrays.py OUTDIR"""
import itertools, os, sys
D = sys.argv[1]; os.makedirs(D, exist_ok=True)
T = {'u8x2': ('Array<u8,2>', 'Array<u8,2>{u8(1),u8(2)}'), 'u8x3': ('Array<u8,3>', 'Array<u8,3>{u8(1),u8(2),u8(3)}')}
SEE = lambda z, v: f"let e{z} = loan_read({z}) {{ |q| read(element(array_span(q), usize(1))) }}; assert(e{z} == u8({v}));"
def wr(p, how):
    if how == 'loop': return f"loop (i = usize(0)) {{ if (i < usize(2)) {{ let old = replace(element(array_span({p}), i), u8(9)); continue(i + usize(1)); }} else {{ break unit; }} }}"
    return f"let old = replace(element(array_span({p}), usize(1)), u8(9)); unit"
def emit(n, t): open(f"{D}/{n}.nl", 'w').write(t)
for ta, tb in (('u8x2', 'u8x2'), ('u8x2', 'u8x3')):
    tag = 'same' if ta == tb else 'diff'
    sig = {'a': f"a: ref<write,{T[ta][0]}>", 'b': f"b: ref<write,{T[tb][0]}>", 'k': 'k: u8'}
    init = f"let x = {T[ta][1]}; let y = {T[tb][1]};"
    for how in ('loop', 'once'):
        for target in 'ab':
            see = SEE('x', 9 if target == 'a' else 2) + SEE('y', 9 if target == 'b' else 2)
            for order in ('ab', 'ba', 'abk', 'akb', 'kba'):
                act = {'a': 'p', 'b': 'q', 'k': 'u8(0)'}
                emit(f"helper.{tag}.{how}.write-{target}.order-{order}",
                     f"fn h({', '.join(sig[c] for c in order)}) -> unit {{ {wr(target, how)} }}\n"
                     f"fn main() -> unit {{ {init} loan_write(x) {{ |p| loan_write(y) {{ |q| h({', '.join(act[c] for c in order)}) }} }}; {see} unit }}\n")
            for nest in ('ab', 'ba'):
                z = {'a': 'x', 'b': 'y'}
                emit(f"direct.{tag}.{how}.write-{target}.nest-{nest}",
                     f"fn main() -> unit {{ {init} loan_write({z[nest[0]]}) {{ |{nest[0]}| loan_write({z[nest[1]]}) {{ |{nest[1]}| {wr(target, how)} }} }}; {see} unit }}\n")
    both = lambda f: f"fn h({sig['a']}, {sig['b']}) -> unit {{ {f} }}\nfn main() -> unit {{ {init} loan_write(x) {{ |p| loan_write(y) {{ |q| h(p, q) }} }}; {SEE('x', 9)} {SEE('y', 9)} unit }}\n"
    emit(f"both.{tag}.two-loops", both(wr('a', 'loop') + '; ' + wr('b', 'loop')))
    emit(f"both.{tag}.one-loop", both("loop (i = usize(0)) { if (i < usize(2)) { let o = replace(element(array_span(a), i), u8(9)); let p = replace(element(array_span(b), i), u8(9)); continue(i + usize(1)); } else { break unit; } }"))
    # a read formal after the written one must not matter
    r = sig['b'].replace('write', 'read')
    emit(f"mixed.{tag}.write-then-read", f"fn h({sig['a']}, {r}) -> unit {{ {wr('a', 'loop')} }}\nfn main() -> unit {{ {init} loan_write(x) {{ |p| loan_read(y) {{ |q| h(p, q) }} }}; {SEE('x', 9)} {SEE('y', 2)} unit }}\n")
    emit(f"split.{tag}.one-helper-each", f"fn h1({sig['a']}) -> unit {{ {wr('a', 'loop')} }}\nfn h2({sig['b']}) -> unit {{ {wr('b', 'loop')} }}\nfn h({sig['a']}, {sig['b']}) -> unit {{ h1(a); h2(b); unit }}\nfn main() -> unit {{ {init} loan_write(x) {{ |p| loan_write(y) {{ |q| h(p, q) }} }}; {SEE('x', 9)} {SEE('y', 9)} unit }}\n")
