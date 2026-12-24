import re,io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    from emit_cmp import *
def alpha(t):
    d={}
    return re.sub(r'\bnl_[a-z_]*\d+(_\d+)*\b',lambda m:d.setdefault(m[0],f'v{len(d)}'),t)
s=open(P+'musl/t2_condins_ok.nl').read()
a,b=[re.sub(r'\s+\n','\n',emit(specialise(s,[x]))) for x in(1,0)]
A,B=[ {m[1]:1 for m in re.finditer(r'(nl_fn_\d+)',x)} for x in(a,b)]
def fn(x,n):
    i=x.rindex(f'static void {n}('); j=x.index('\n}\n',i); return alpha(x[i:j])
for n in('nl_fn_10','nl_fn_13'):
    try: print(n,'same after renaming:',fn(a,n)==fn(b,n))
    except ValueError: print(n,'absent in one')
