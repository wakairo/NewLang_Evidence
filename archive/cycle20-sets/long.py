"""long.py: one ordinary function of 150 to 500 lines, with branches, loops and calls mixed (#2567, #2598, cycle 20). A deliberately enlarged test.
  long.py sections COMPILER                 each section alone in a short function: the set itself is right, and COMPILER takes and refuses them
  long.py run COMPILER OUT.json [--jobs N] [--seeds 4,5,6]  verdict, seconds, memory of the long ones; bad ones have one fault, early, in the middle or late
  long.py --write DIR
Topics: steps (fill in a record from a text, step by step, with early returns), vm (a loop that runs byte codes, one `if` for each code),
kinds (a match over many kinds of event, with work in each arm), mixed (steps, then such a loop, then such a match).
The sections come from fixed lists, in a random order with random numbers; they are not taken from real programs, but no section repeats with
only its names changed. Truth: a section is run alone by cycle19-scale/pank.py (good: no broken run; bad: a broken run is found).
A long program is right when all of its sections are; every section says itself what it needs from its place."""
import sys,random,pathlib,subprocess,json,re,os,time,resource,tempfile,collections
from concurrent.futures import ThreadPoolExecutor
HERE=pathlib.Path(__file__).resolve().parent; sys.path.append(str(HERE.parent/'cycle19-scale')); import pank
C=pank.Cell; ind=lambda t,k=1:'\n'.join('    '*k+l if l else l for l in t.split('\n'))
HEAD='''struct Record { used: usize, errors: usize, width: usize, last: u8 }
sum Class { Digit(usize), Letter, Space, Other(u8), }
fn find(s: span<read,u8>, from: usize, what: u8) -> Option<usize> {
    loop (i = from) {
        if (i >= len(s)) { return Option<usize>::None; } else { unit };
        if (read(element(s, i)) == what) { return Option<usize>::Some(i); } else { unit };
        continue(i + usize(1));
    }
}
fn classify(c: u8) -> Class {
    if (c >= u8(48) && c <= u8(57)) { return Class::Digit(usize(c - u8(48))); } else { unit };
    if (c >= u8(97) && c <= u8(122)) { return Class::Letter; } else { unit };
    if (c == u8(32)) { Class::Space } else { Class::Other(c) }
}
fn total(s: span<read,u8>) -> usize {
    loop (i = usize(0), sum = usize(0)) {
        if (i >= len(s) || sum > usize(100000)) { break sum; } else { unit };
        continue(i + usize(1), sum + usize(read(element(s, i))));
    }
}
fn note(r: ref<write,Record>) -> unit {
    let e = read(r@errors);
    if (e < usize(1000)) { store(r@errors, e + usize(1)); } else { unit };
}
'''
# a section: (good text, text to replace, the wrong text). k is a new number for its names
def st_field(r,k):
    n=r.randint(1,4); m=r.randint(1,200)
    return f'''if (len(s) <= usize({n})) {{
    note(r);
    return usize({r.randint(1,90)});
}} else {{ unit }};
let head{k} = read(element(s, usize({n})));
if (head{k} > u8({m})) {{ store(r@last, head{k}); }} else {{ store(r@width, usize(head{k})); }};''','<= usize','< usize'
def st_count(r,k):
    c=r.randint(0,120)
    return f'''let count{k} = loop (i = usize(0), c = usize(0)) {{
    if (i >= len(s)) {{ break c; }} else {{ unit }};
    let here = read(element(s, i));
    if (here == u8({c})) {{ continue(i + usize(1), c + usize(1)); }} else {{ unit }};
    if (here == u8({c+1})) {{ break c; }} else {{ unit }};
    continue(i + usize(1), c);
}};
if (count{k} > usize({r.randint(2,40)})) {{ note(r); }} else {{ unit }};''','i >= len(s)','i > len(s)'
def st_find(r,k):
    c=r.randint(0,60); d=r.randint(2,9)
    return f'''match find(s, usize({r.randint(0,3)}), u8({c})) {{
    None => {{ store(r@errors, usize({d})); }},
    Some(at) => {{
        if (at < len(s) && at < len(w)) {{
            store(element(w, at), read(element(s, at)));
        }} else {{
            note(r);
        }};
    }},
}};''',' && at < len(w)',''
def st_put(r,k):
    v=r.randint(0,255)
    return f'''let used{k} = read(r@used);
if (used{k} >= len(w)) {{
    note(r);
    return usize({r.randint(100,190)});
}} else {{ unit }};
store(element(w, used{k}), u8({v}));
store(r@used, used{k} + usize(1));''','>= len(w)','> len(w)'
def st_mean(r,k):
    return f'''let sum{k} = total(s);
let parts{k} = read(r@width);
let mean{k} = if (parts{k} != usize(0)) {{ sum{k} / parts{k} }} else {{ usize({r.randint(0,9)}) }};
if (mean{k} < len(t)) {{
    store(element(t, mean{k}), sum{k});
}} else {{
    if (sum{k} > usize({r.randint(10,900)})) {{ note(r); }} else {{ unit }};
}};''',f'if (parts{k} != usize(0))',f'if (sum{k} != usize(0))'
def st_window(r,k):
    a=r.randint(0,3); b=r.randint(1,4)
    return f'''if (len(s) >= usize({a+b})) {{
    let part = subspan(s, usize({a}), usize({b}));
    let sum = total(part);
    if (sum == usize({r.randint(0,300)})) {{ return usize({r.randint(200,290)}); }} else {{ unit }};
    if (n < len(part)) {{ store(r@last, read(element(part, n))); }} else {{ unit }};
}} else {{
    store(r@width, usize({a+b}));
}};''','n < len(part)','n < len(s)'
def st_class(r,k):
    return f'''if (n < len(s)) {{
    match classify(read(element(s, n))) {{
        Digit(d) => {{
            if (d < len(t)) {{ store(element(t, d), n); }} else {{ unit }};
        }},
        Letter => {{ store(r@width, usize({r.randint(1,30)})); }},
        Space => {{ unit }},
        Other(c) => {{
            if (c > u8({r.randint(100,250)})) {{ note(r); }} else {{ store(r@last, c); }};
        }},
    }};
}} else {{ unit }};''','if (d < len(t))','if (n < len(t))'
def st_shift(r,k):
    d=r.randint(1,3)
    return f'''loop (i = usize({d})) {{
    if (i >= len(t)) {{ break unit; }} else {{ unit }};
    let before = read(element(t, i - usize({d})));
    let now = read(element(t, i));
    if (before > now) {{
        store(element(t, i - usize({d})), now);
        store(element(t, i), before);
    }} else {{ unit }};
    continue(i + usize(1));
}};''',f'loop (i = usize({d}))',f'loop (i = usize({d-1}))'
def st_pairs(r,k):
    return f'''let pairs{k} = loop (i = usize(0), found = usize(0)) {{
    if (i >= len(s) || found > usize({r.randint(20,99)})) {{ break found; }} else {{ unit }};
    let more = loop (j = i + usize(1), c = usize(0)) {{
        if (j >= len(s) || c > usize({r.randint(3,9)})) {{ break c; }} else {{ unit }};
        if (read(element(s, i)) == read(element(s, j))) {{ continue(j + usize(1), c + usize(1)); }} else {{ unit }};
        continue(j + usize(1), c);
    }};
    if (more > usize(0) && i < len(w)) {{ store(element(w, i), u8({r.randint(0,255)})); }} else {{ unit }};
    continue(i + usize(1), found + usize(1));
}};
if (pairs{k} == usize({r.randint(0,9)})) {{ store(r@last, u8({r.randint(0,9)})); }} else {{ unit }};''',f' && i < len(w)',''
def st_room(r,k):
    a=r.randint(1,9)
    return f'''let want{k} = read(r@width);
if (want{k} > len(w)) {{ return usize({r.randint(300,390)}); }} else {{ unit }};
let room{k} = len(w) - want{k};
if (room{k} >= usize({a})) {{
    let place{k} = want{k} + usize({a-1});
    store(element(w, place{k}), u8({r.randint(0,255)}));
}} else {{
    note(r);
    if (n == usize({r.randint(0,9)})) {{ return room{k}; }} else {{ unit }};
}};''',f'usize({a-1});',f'usize({a});'
STEPS=[st_field,st_count,st_find,st_put,st_mean,st_window,st_class,st_shift,st_pairs,st_room]
# byte codes: inside loop (pc, sp, left); `op` and `next` are known; next = pc + 1 <= len(s); t is the stack
def c_wrap(c,body): return f'if (op == u8({c})) {{\n{ind(body)}\n}} else {{ unit }};'
def vm_push(r,k): return c_wrap(k,f'''if (sp >= len(t)) {{ break usize({r.randint(1,99)}); }} else {{ unit }};
store(element(t, sp), usize({r.randint(0,999)}));
continue(next, sp + usize(1), left - usize(1));'''),'sp >= len(t)','sp > len(t)'
def vm_two(r,k):
    e,g=r.choice([('a / usize(2) + b / usize(2)',''),('a % usize(1000) * { b % usize(1000) }','')])
    return c_wrap(k,f'''if (sp < usize(2) || sp > len(t)) {{ break usize({r.randint(1,99)}); }} else {{ unit }};
let a = read(element(t, sp - usize(1)));
let b = read(element(t, sp - usize(2)));
store(element(t, sp - usize(2)), {e});
continue(next, sp - usize(1), left - usize(1));'''),'sp < usize(2)','sp < usize(1)'
def vm_div(r,k): return c_wrap(k,f'''if (sp < usize(2) || sp > len(t)) {{ break usize({r.randint(1,99)}); }} else {{ unit }};
let under = read(element(t, sp - usize(1)));
if (under == usize(0)) {{
    note(r);
    break usize({r.randint(1,99)});
}} else {{ unit }};
let over = read(element(t, sp - usize(2)));
store(element(t, sp - usize(2)), over / under);
continue(next, sp - usize(1), left - usize(1));'''),'if (under == usize(0))','if (under == usize(1))'
def vm_jump(r,k): return c_wrap(k,f'''if (next >= len(s)) {{ break usize({r.randint(1,99)}); }} else {{ unit }};
let to = usize(read(element(s, next)));
if (n == usize({r.randint(0,5)}) && to <= len(s)) {{ continue(to, sp, left - usize(1)); }} else {{ unit }};
continue(next + usize(1), sp, left - usize(1));'''),'next >= len(s)','next > len(s)'
def vm_emit(r,k): return c_wrap(k,f'''let used = read(r@used);
if (used < len(w)) {{
    store(element(w, used), u8({r.randint(0,255)}));
    store(r@used, used + usize(1));
}} else {{ note(r); }};
continue(next, sp, left - usize(1));'''),'used < len(w)','used <= len(w)'
def vm_drop(r,k): return c_wrap(k,f'''if (sp == usize(0)) {{ break usize({r.randint(1,99)}); }} else {{ unit }};
continue(next, sp - usize(1), left - usize(1));'''),'sp == usize(0)','sp == usize(1)'
def vm_call(r,k): return c_wrap(k,f'''match find(s, next, u8({r.randint(0,99)})) {{
    None => {{ note(r); }},
    Some(at) => {{ if (at < len(w)) {{ store(element(w, at), op); }} else {{ unit }}; }},
}};
if (read(r@errors) > usize({r.randint(3,30)})) {{ break sp; }} else {{ unit }};
continue(next, sp, left - usize(1));'''),'if (at < len(w))','if (at < len(s))'
def vm_top(r,k): return c_wrap(k,f'''if (sp > usize(0) && sp <= len(t)) {{
    let top = read(element(t, sp - usize(1)));
    if (top > usize({r.randint(0,50)})) {{ store(r@width, top); }} else {{ store(element(t, sp - usize(1)), top + usize({r.randint(1,9)})); }};
}} else {{ note(r); }};
continue(next, sp, left - usize(1));'''),'sp > usize(0) && ',''
VM=[vm_push,vm_two,vm_div,vm_jump,vm_emit,vm_drop,vm_call,vm_top]
def loop_of(b): return '''loop (pc = usize(0), sp = usize(0), left = usize(500)) {
    if (pc >= len(s) || left == usize(0)) { break sp; } else { unit };
    let op = read(element(s, pc));
    let next = pc + usize(1);
'''+ind('\n'.join(b))+'\n    continue(next, sp, left - usize(1));\n}'
# arms of a match: x is what the event carries
def ev_read(r,k): return f'''if (x < len(s)) {{
    let c = read(element(s, x));
    if (c == u8({r.randint(0,9)})) {{ note(r); }} else {{ store(r@last, c); }};
    usize(c)
}} else {{ usize({r.randint(1,99)}) }}''','x < len(s)','x < len(t)'
def ev_sub(r,k): return f'''let have = read(r@width);
if (have < x) {{
    note(r);
    x - have
}} else {{
    store(r@width, have - x);
    have
}}''','have < x','have > x'
def ev_fill(r,k): return f'''loop (i = x) {{
    if (i >= len(w)) {{ break i; }} else {{ unit }};
    store(element(w, i), u8({r.randint(0,255)}));
    if (i > usize({r.randint(20,200)})) {{ break usize(0); }} else {{ unit }};
    continue(i + usize(1));
}}''','i >= len(w)','i > len(w)'
def ev_unit(r,k): return f'''let e = read(r@errors);
let q = if (e == usize(0)) {{ usize({r.randint(0,9)}) }} else {{ n / e }};
store(r@errors, usize(0));
q''','e == usize(0)','e == usize(1)'
def ev_swap(r,k): return f'''if (x < len(t) && n < len(t)) {{
    let a = read(element(t, x));
    store(element(t, x), read(element(t, n)));
    store(element(t, n), a);
    a
}} else {{ usize({r.randint(1,99)}) }}''',' && n < len(t)',''
def ev_part(r,k): return f'''if (x > len(s)) {{ return usize({r.randint(1,99)}); }} else {{ unit }};
let rest = subspan(s, x, len(s) - x);
let sum = total(rest);
if (sum > usize({r.randint(5,500)})) {{ note(r); }} else {{ unit }};
sum''','if (x > len(s))','if (n > len(s))'
EV=[ev_read,ev_sub,ev_fill,ev_swap,ev_part]
SIG='(e: Event, s: span<read,u8>, w: span<write,u8>, t: span<write,usize>, r: ref<write,Record>, n: usize) -> usize'
class Make:
    def __init__(s,seed): s.r=random.Random(seed); s.k=0; s.bag=[]
    def pick(s,L):
        if not any(x in L for x in s.bag): s.bag+=s.r.sample(L,len(L))
        x=next(x for x in s.bag if x in L); s.bag.remove(x); return x
    def part(s,L): s.k+=1; f=s.pick(L); g,a,b=f(s.r,s.k); assert g.count(a)>=1,(f,a); return f.__name__,g,g.replace(a,b,1)
KINDS=14          # a sum has at most 16 variants in today's compiler: more events of a kind stand in the same arm
def arm(L): return L[0] if len(L)==1 else '\n'.join(f'let v{j} = {{\n{ind(a)}\n}};' for j,a in enumerate(L))+'\n'+' + '.join(f'v{j} % usize(1000)' for j in range(len(L)))
def join(kinds,steps,loop,arms,fault=None):
    """the text; fault: (list, index) of the one section that is wrong"""
    p=lambda n,L:[x[2] if fault==(n,i) else x[1] for i,x in enumerate(L)]
    ev='sum Event { '+''.join(f'K{i}(usize), ' for i in range(min(len(arms),KINDS) or 1))+'}\n'; body='\n'.join(p('steps',steps)); tail='n'
    if loop: l=loop_of(p('loop',loop)); body+=('\n' if body else '')+f'let ran = {l};' ; tail='ran'
    if arms: body+=('\n' if body else '')+'match e {\n'+'\n'.join(f'    K{i}(x) => {{\n{ind(arm(p("arms",arms)[i::KINDS]),2)}\n    }},' for i in range(min(len(arms),KINDS)))+'\n}'; tail=None
    return ev+HEAD+f'fn long{SIG} {{\n{ind(body)}\n'+(f'    {tail}\n' if tail else '')+'}\n'
def build(topic,lines,seed):
    m=Make(f'{topic}{lines}{seed}'); st,lo,ar=[],[],[]; size=lambda: join(None,st,lo,ar).split('fn long')[1].count('\n')
    while size()<lines-6:
        x=size()/lines
        if topic=='steps' or topic=='mixed' and x<.45: st.append(m.part(STEPS))
        elif topic=='vm' or topic=='mixed' and x<.75: lo.append(m.part(VM))
        else: ar.append(m.part(EV+[ev_unit]))
    good=join(None,st,lo,ar); places=[(n,i) for n,L in(('steps',st),('loop',lo),('arms',ar)) for i in range(len(L))]; N=len(places); out={'good':good}
    for w,a,b in(('early',0,N//3),('middle',N//3,2*N//3),('late',2*N//3,N)):
        f=next(f for f in iter(lambda: places[m.r.randrange(a,max(b,a+1))],None) if not(f[0]=='steps' and st[f[1]][0]=='st_field' and any(x[0]=='st_field' for x in st[:f[1]])) and not(f[0]=='arms' and ar[f[1]][0]=='ev_part' and any(x[0]=='ev_part' for x in ar[f[1]%KINDS:f[1]:KINDS])))      # the same test stands above it: no fault
        out[w]=join(None,st,lo,ar,f); out[w+' fault']=dict(steps=st,loop=lo,arms=ar)[f[0]][f[1]][0]
    return out
def truth(t,tries=1500):
    p=pank.Program(t); r=random.Random(1); us=lambda: ('usize',r.choice((0,0,1,2,3,4,5,6,9,30,2**64-1))); n=lambda: r.choice((0,1,2,3,4,5,8))
    for _ in range(tries):
        h=lambda ty,k,v: pank.Heap(ty,[C((ty,v())) for _ in range(k)]); near=[int(x) for x in re.findall(r'\bu8\((\d+)\)',t[t.index('fn long'):])] or [0]; by=lambda: r.choice(near) if r.random()<.5 else r.choice((0,1,1,1,2,3,32,48,50,57,99,120,255)); a,b,c=h('u8',n(),by),h('u8',n(),by),h('usize',n(),lambda: r.choice((0,1,2,5,900)))
        rec=pank.Rec('Record',{'used':C(us()),'errors':C(us()),'width':C(us()),'last':C(('u8',by()))})
        v=[pank.Var('Event','K0',C(us())),pank.Span('read','u8',a.c,0,len(a.c),a),pank.Span('write','u8',b.c,0,len(b.c),b),pank.Span('write','usize',c.c,0,len(c.c),c),pank.Ref('write',C(rec)),us()]
        p.steps=0; p.heaps=[]
        try: p.run(0,'long',v)
        except pank.Trap as e: return str(e)
    return None
def run(c):
    f=tempfile.TemporaryFile(); p=subprocess.Popen(c,stdout=subprocess.DEVNULL,stderr=f,preexec_fn=lambda:(resource.setrlimit(resource.RLIMIT_CPU,(120,120)),resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30))))
    _,st,ru=os.wait4(p.pid,0); p.returncode=os.waitstatus_to_exitcode(st); f.seek(0); m=re.findall(r':(\d+):\d+-\d+:\d+: error\(\w+\)\[([A-Z0-9-]+)\]',f.read().decode(errors='replace'))
    return ('ok' if not p.returncode else m[0][1] if m else f'stopped {p.returncode}'),round(ru.ru_utime+ru.ru_stime,2),round(ru.ru_maxrss/1024),int(m[0][0]) if m else None
def check(c,t):
    with tempfile.TemporaryDirectory() as d: (pathlib.Path(d)/'x.nl').write_text(t); return run([c,'--check',d+'/x.nl'])
TOPICS=('steps','vm','kinds','mixed'); SIZES=(150,250,350,500); SEEDS=(1,2,3)
def main():
    A=sys.argv[1:]
    if A[0]=='sections':
        bad=0
        for L,n in((STEPS,'steps'),(VM,'loop'),(EV+[ev_unit],'arms')):
            for f in L:
                for s in range(3):
                    r=random.Random(s); k=1; g,a,b=f(r,k); x=[(f.__name__,g,g.replace(a,b,1))]; o=[]
                    if n=='loop' and f is not vm_push: g=re.sub(r'sp\), usize\(\d+\)','sp), usize(0)',vm_push(r,2)[0]); x.append(('vm_push',g,g))
                    for fault in(None,(n,0)): t=join(None,x if n=='steps' else [],x if n=='loop' else [],x if n=='arms' else [],fault); o+=[truth(t),check(A[1],t)[0]]
                    fine=o[0] is None and o[1]=='ok' and o[2] and o[3]!='ok'; bad+=not fine; 
                    if not fine: print(f.__name__,s,o)
        print('sections that are not as they should be:',bad); return
    global SEEDS
    if '--seeds' in A: SEEDS=tuple(map(int,A[A.index('--seeds')+1].split(',')))
    P=[(t,l,s,build(t,l,s)) for t in TOPICS for l in SIZES for s in SEEDS]
    if A[0]=='--write':
        d=pathlib.Path(A[1]); d.mkdir(parents=True,exist_ok=True)
        for t,l,s,o in P:
            for w in('good','early','middle','late'): (d/f'{t}-{l}-{s}-{w}.nl').write_text(o[w])
        return
    jobs=int(A[A.index('--jobs')+1]) if '--jobs' in A else 2; J=[(t,l,s,w,o[w]) for t,l,s,o in P for w in('good','early','middle','late')]
    with ThreadPoolExecutor(jobs) as ex: R=dict(zip([j[:4] for j in J],ex.map(lambda j: check(A[1],j[4]),J)))
    print('| topic | lines | good accepted | seconds | MB | bad refused at the fault, by another code | FALSE | codes of refused good |\n|---|---|---|---|---|---|---|---|')
    for t in TOPICS:
        for l in SIZES:
            g=[R[t,l,s,'good'] for s in SEEDS]; b=[R[t,l,s,w] for s in SEEDS for w in('early','middle','late')]; at=[x for x in b if re.match(r'SPAN-|INTEGER-AR|USIZE-|SUBSPAN',x[0])]
            print('|',t,'|',l,'|',f'{sum(x[0]=="ok" for x in g)}/{len(g)}','|',' '.join(str(x[1]) for x in g),'|',max(x[2] for x in g+b),'|',f'{len(at)}, {sum(x[0]!="ok" for x in b)-len(at)}','|',sum(x[0]=='ok' for x in b),'|',', '.join(f'{x[0]} at line {x[3]-32 if x[3] else "-"}' for x in g if x[0]!='ok'),'|')
    json.dump({'-'.join(map(str,k)):v for k,v in R.items()},open(A[2],'w'))
if __name__=='__main__': main()
