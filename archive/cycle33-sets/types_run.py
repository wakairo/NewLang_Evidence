"""types_run.py COMPILER MTYPES.py OUT: the 190 combinations of types of #2662 (the table and the programs are Track M's cycle33_m/types.py, branch track-m-memo), here with
a test of the value at the place where it is used, and what becomes C is built with ASan and UBSan and run. M's tool stops at the C. Also each one with the value taken through `if`
(a condition that an allocation decides), which the table does not speak about: only an observation."""
import sys,subprocess,pathlib,io,contextlib,re,collections
from concurrent.futures import ThreadPoolExecutor
C,MT,O=sys.argv[1],sys.argv[2],pathlib.Path(sys.argv[3]); O.mkdir(parents=True,exist_ok=True); src=open(MT).read(); src=src[:src.index("print('| 中身")]; argv=sys.argv; sys.argv=['x',C,str(O/'m')]; G={}; exec(src,G); sys.argv=argv
T,W,TABLE=G['T'],G['W'],G['TABLE']
A={'u8':('let u = X;',' assert(u == u8(3));'),'u16':('let u = X;',' assert(u == u16(3));'),'m8':('let u = X;',' assert(u == m8(3));'),'bool':('let u = X;',' assert(u);'),'byte':('let u = X;','  let z9 = u8(u); assert(z9 == u8(3));'),
'struct':('let u = X@a;',' assert(u == u8(1));'),'sum':('k }, };',' assert(u == u8(1));'),'Array':('let u = X;',' let z9 = loan_read(u) { |r| read(element(array_span(r), usize(1))) }; assert(z9 == u8(2));'),'link struct':('let u = X@k;',' assert(u == u8(1));'),
'struct with HeapArray':('release_heap(data);',' assert(n == u8(1));'),'struct with LifetimeDomain':('finalize_domain(life);',' assert(n == u8(1));'),'span':('let u = len(X);',' assert(u == usize(2));'),'ref':('let u = read(X);',' assert(u == u16(7));')}
for k,(a,b) in A.items():
    t=list(T[k]); assert t[3].endswith(a),(k,t[3]); t[3]+=b; T[k]=tuple(t)
t=list(T['Owner']); t[3]=t[3].replace('let sl =','let z9 = loan_read(life) { |s| read(ref_from_ptr(read, at, s)) }; assert(z9 == u16(7)); let sl =',1); assert 'assert' in t[3]; T['Owner']=tuple(t)
def one(j):
    c,i,w,jn,k,thr=j; e=TABLE[c][i]; e=e[jn] if len(e)>1 else e; s=G['program'](c,w,k)
    if thr:
        n=s.replace('    unit\n}\nfn main','    unit\n}\nfn main'); m=re.search(r'let v1 = ([^;]*);',s)
        if not m or (c,w)==('span','Option'): return None
        s=s.replace(m[0],f'let t = match try_heap_array<u8>(usize(1)) {{ None => {{ false }}, Some(h9) => {{ release_heap(h9); true }}, }}; let v1 = if (t) {{ {m[1]} }} else {{ {m[1]} }};',1)
    f=O/(f'{c}-{w}-{k}{"-if" if thr else ""}.nl'.replace(' ','_')); f.write_text(s); q=lambda *a:subprocess.run([C,*a,str(f)],capture_output=True,text=True); code=lambda p:'ok' if p.returncode==0 else (re.search(r'\[([A-Z0-9-]+)\]',p.stderr+p.stdout) or [0,f'exit {p.returncode}'])[1]
    a=code(q('--check')); b=code(q('--emit-c17-to',str(f)+'.c')); r='-'
    if b=='ok': g=subprocess.run(['gcc','-std=c17','-O1','-g0','-fsanitize=address,undefined','-fno-sanitize-recover=all',str(f)+'.c','-o',str(f)+'.x'],capture_output=True,text=True); r='BUILD' if g.returncode else 'right' if subprocess.run([str(f)+'.x'],capture_output=True).returncode==0 else 'WRONG'
    return c,w,k,e,a,b,r,thr
J=[(c,i,w,j,k,thr) for thr in(False,True) for c in T for i,w in enumerate(W) for j,k in enumerate(('arg','ret','match')) if not(k=='match' and w in('plain','struct'))]
with ThreadPoolExecutor(4) as x: R=[r for r in x.map(one,J) if r]
M=[r for r in R if not r[7]]; print('combinations',len(M),dict(collections.Counter(r[3] for r in M))); print('\n| type | wrapped in | carried by | table | --check | C | run |\n'+'| --- '*7+'|')
for r in M:
    good=r[3]=='N' or (r[3]=='A' and r[4:7]==('ok','ok','right')) or (r[3] in 'DR' and r[4]!='ok' and r[5]!='ok')
    if not good: print('| '+' | '.join(r[:7])+' |')
print('\nran right',sum(r[6]=='right' for r in M),'WRONG or not built',[r for r in M if r[6] in('WRONG','BUILD')]); I=[r for r in R if r[7]]
print('through if, where the table allows the type and the plain form passes:',sum(1 for r in I if r[3]=='A' and any(m[:3]==r[:3] and m[5]=='ok' for m in M)),'pass',sum(1 for r in I if r[3]=='A' and r[5]=='ok'))
for r in I:
    if r[3]=='A' and r[5]!='ok' and any(m[:3]==r[:3] and m[5]=='ok' for m in M): print('  refused through if:',r[:7])
print('  wrong when run:',[r[:7] for r in I if r[6] in('WRONG','BUILD')],'| allowed through if though the table does not:',[r[:6] for r in I if r[3] in 'DR' and r[5]=='ok'])
