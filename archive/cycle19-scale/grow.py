"""grow.py list DIR | run COMPILER OUT.json [AXIS...]: how the check and the C grow, one thing at a time (#2591).
Each axis is made at about 250, 500, 1,000 and 2,000 lines. `ok`: a safe program. `bad`: the same with one access outside the
span, in the last function, so everything before it is checked. CPU time, median of 3 (1 above 5 s), and peak memory; one run at a time.
THE LINE (fixed before any candidate of cycle 19): from 500 to 2,000 lines (4 times; `arms`: from 22 to 90) time and memory grow at
most 6 times,
after 0.01 s and 12 MB of an empty program are taken off. Where 2,000 lines take under 0.5 s, or under 100 MB, that growth is not read (`arms`: 0.1 s).
Also printed, not part of that line: 10 s and 1,024 MB at 1,000 lines. A run ends at 120 s or 8 GB."""
import sys,re,json,pathlib,subprocess,tempfile,os,resource,time,statistics
SIZES=(250,500,1000,2000); ARMS=(12,22,45,90)  # a body has at most 64 arms, about 110 lines of `arms`: that axis has its own sizes
sizes=lambda x:ARMS if x=='arms' else SIZES
HEAD='fn use_all(s: span<write,u8>, n: usize) -> usize {\n    if (n < len(s)) { store(element(s, n), u8(1)); n } else { usize(0) }\n}\n'
def leaf(name,i,call=''):  # ten lines: a guard, a loop, a sum
    return f'''fn {name}(s: span<write,u8>, a: usize) -> usize {{
    if (a >= len(s)) {{ return usize({i%7}); }} else {{ unit }};
    let c = read(element(s, a));{call}
    loop (i = usize(0)) {{
        if (i >= len(s)) {{ break unit; }} else {{ unit }};
        if (read(element(s, i)) == c) {{ store(element(s, i), u8({i%200})); }} else {{ unit }};
        continue(i + usize(1));
    }};
    a / usize({i%9+1})
}}
'''
BADTAIL='fn wrong(s: span<write,u8>, a: usize) -> unit {\n    if (a > len(s)) { return unit; } else { unit };\n    store(element(s, a), u8(1))\n}\n'
def main_fn(b): return 'export(c) fn go(nonnull s: span<write,u8>, a: usize) -> usize {\n'+b+'\n}\n'
def arms(n):        # one function with more and more branches, each on the value of the one before
    t='fn long(s: span<write,u8>, a: usize) -> usize {\n    let x0 = a;\n'
    for i in range((n-7)//5): t+=f'    let x{i+1} = if (x{i} < len(s)) {{\n        store(element(s, x{i}), u8({i%200}));\n        if (read(element(s, x{i})) == u8(7)) {{ x{i} / usize({i%5+2}) }} else {{ usize({i%50}) }}\n    }} else {{ usize({i%9}) }};\n    if (x{i+1} > usize(1000)) {{ return x{i+1}; }} else {{ unit }};\n'
    return t+f'    x{(n-7)//5}\n}}\n'+main_fn('    long(s, a)')
def straight(n):    # one long function with one test at the top: reads, sums and writes in a row
    return 'fn long(s: span<write,u8>, a: usize) -> usize {\n    if (len(s) < usize(64) || a > usize(1000)) { return usize(0); } else { unit };\n    let y0 = a;\n'+''.join(f'    let y{i+1} = {{ y{i} / usize({i%7+2}) }} + usize({i%50});\n    store(element(s, usize({i%64})), u8({i%200}));\n' for i in range((n-10)//2))+f'    y{(n-10)//2}\n}}\n'+main_fn('    long(s, a)')
def apart(n):       # as `straight`, but no step uses the one before it (added after main was seen, before any candidate)
    return 'fn long(s: span<write,u8>, a: usize) -> usize {\n    if (len(s) < usize(64) || a > usize(1000)) { return usize(0); } else { unit };\n'+''.join(f'    let y{i} = {{ a / usize({i%7+2}) }} + usize({i%50});\n    store(element(s, usize({i%64})), u8({i%200}));\n' for i in range((n-10)//2))+f'    y0\n}}\n'+main_fn('    long(s, a)')
def functions(n):   # functions that do not call each other
    k=(n-10)//10; return ''.join(leaf(f'f{i}',i) for i in range(k))+main_fn(f'    f{k-1}(s, a)')
def calls(n):       # the same function, called from one place per two lines, with unknown arguments
    k=(n-10)//10; return HEAD+''.join(f'fn f{i}(s: span<write,u8>, a: usize) -> usize {{\n'+''.join(f'    let b{j} = use_all(s, {"a" if not j else f"b{j-1}"});\n' for j in range(8))+'    b7\n}\n' for i in range(k))+main_fn(f'    f{k-1}(s, a)')
def known(n):       # the same, and every call gives another known number
    k=(n-10)//10; return HEAD+''.join(f'fn f{i}(s: span<write,u8>, a: usize) -> usize {{\n'+''.join(f'    let b{j} = use_all(s, usize({i*8+j}));\n' for j in range(8))+'    b7\n}\n' for i in range(k))+main_fn(f'    f{k-1}(s, a)')
def depth(n):       # each function calls the one before it twice
    k=(n-10)//10; return leaf('f0',0)+''.join(leaf(f'f{i}',i,f' let b = f{i-1}(s, a / usize(2)); let d = f{i-1}(s, b);') for i in range(1,k))+main_fn(f'    f{k-1}(s, a)')
def mutual(n):      # each function calls three before it: no ring
    k=(n-10)//10; return leaf('f0',0)+leaf('f1',1)+leaf('f2',2)+''.join(leaf(f'f{i}',i,f' let b = f{i-1}(s, a / usize(2)); let d = f{i-2}(s, b); let e = f{i-3}(s, d);') for i in range(3,k))+main_fn(f'    f{k-1}(s, a)')
def rings(n):       # rings of four functions that call each other (recursion)
    k=(n-10)//40*4; return ''.join(leaf(f'f{i}',i,f' if (a == usize(0)) {{ return a; }} else {{ unit }}; let b = f{i//4*4+(i+1)%4}(s, a / usize(2));') for i in range(k))+main_fn(f'    f{k-1}(s, a)')
def ring(n):        # one ring of all the functions
    k=(n-10)//10; return ''.join(leaf(f'f{i}',i,f' if (a == usize(0)) {{ return a; }} else {{ unit }}; let b = f{(i+1)%k}(s, a / usize(2));') for i in range(k))+main_fn(f'    f{k-1}(s, a)')
def others(n):      # a fixed program of about 100 lines, and declarations and functions that nothing uses
    fixed=''.join(leaf(f'f{i}',i,f' let b = f{i-1}(s, a / usize(2));' if i else '') for i in range(9)); t=''; k=(n-110)//14
    for i in range(k): t+=f'struct S{i} {{\n    a: usize,\n    b: u32,\n    c: bool,\n}}\nsum E{i} {{\n    None,\n    One(u32),\n    Two(S{i}),\n}}\nfn unused{i}(x: S{i}) -> usize {{\n    if (x@c) {{ x@a }} else {{ usize(x@b) }}\n}}\n\n'
    return t+fixed+main_fn('    f8(s, a)')
AXES=dict(arms=arms,straight=straight,apart=apart,functions=functions,calls=calls,known=known,depth=depth,mutual=mutual,rings=rings,ring=ring,others=others)
def text(axis,n,bad):
    t=AXES[axis](n)
    if not bad: return t
    if axis in('arms','straight','apart'): m=re.search(r'    \w+\n\}\nexport',t).start(); return t[:m]+'    store(element(s, a), u8(1));\n'+t[m:]
    i=t.index('export(c)'); return t[:i]+BADTAIL+t[i:]
def run(c):
    f=tempfile.TemporaryFile(); p=subprocess.Popen(c,stdout=subprocess.DEVNULL,stderr=f,preexec_fn=lambda:(resource.setrlimit(resource.RLIMIT_CPU,(120,120)),resource.setrlimit(resource.RLIMIT_AS,(8<<30,8<<30))))
    _,st,ru=os.wait4(p.pid,0); p.returncode=os.waitstatus_to_exitcode(st); f.seek(0); m=re.findall(r'\[([A-Z0-9-]+)\]',f.read().decode(errors='replace'))
    return ('ok' if not p.returncode else m[0] if m else f'stopped {p.returncode}'),ru.ru_utime+ru.ru_stime,ru.ru_maxrss/1024
def med(c):
    r=run(c); a=[r] if r[1]>5 else [r,run(c),run(c)]; return r[0],round(statistics.median(x[1] for x in a),3),round(max(x[2] for x in a))
def growth(a,b,off,small): return None if b<small else max(b-off,0)/max(a-off,1e-3 if off<1 else 1)
def main():
    if sys.argv[1]=='list':
        d=pathlib.Path(sys.argv[2]); d.mkdir(exist_ok=True); 
        for x in AXES:
            for n in sizes(x):
                for b in(0,1): (d/f'{x}-{n}-{"bad" if b else "ok"}.nl').write_text(text(x,n,b))
        return
    comp,out=sys.argv[2:4]; res={}
    print('| axis | program | stage | 250 | 500 | 1,000 | 2,000 | growth of time, memory | line | 10 s, 1,024 MB |\n|---|---|---|---|---|---|---|---|---|---|')
    for x in sys.argv[4:] or AXES:
        for bad in(0,1):
            for stage in(('check','C') if not bad else('check',)):
                row=[]
                for n in sizes(x):
                    d=tempfile.mkdtemp(); t=text(x,n,bad); (pathlib.Path(d)/'x.nl').write_text(t)
                    r=med([comp,'--check',d+'/x.nl'] if stage=='check' else [comp,'--emit-c-library',d+'/o',d+'/x.nl']); row.append((*r,t.count('\n'))); subprocess.run(['rm','-rf',d])
                res[f'{x} {"bad" if bad else "ok"} {stage}']=row; want='ok' if not bad else 'SPAN-ELEMENT-BOUNDS'
                g=growth(row[1][1],row[3][1],.01,.5 if x!='arms' else .1),growth(row[1][2],row[3][2],12,100); right=all(r[0]==want for r in row[1:])
                line='stops' if not right else 'met' if all(v is None or v<=6 for v in g) else 'NOT met'
                print('|',x,'|','bad' if bad else 'ok','|',stage,'|',' | '.join((f'{r[1]:.2f} s, {r[2]} MB' if r[0]==want else f'{r[0]} {r[1]:.2f} s, {r[2]} MB') for r in row),'|',', '.join('small' if v is None else f'{v:.1f}' for v in g),'|',line,'|','met' if right and row[2][1]<=10 and row[2][2]<=1024 else 'NOT met','|',flush=True)
    json.dump(res,open(out,'w'))
main()
