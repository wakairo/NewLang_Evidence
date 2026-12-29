# random nested calls with answers, compared with python; EXE N SEED
import random,subprocess,sys,tempfile,os
exe,n,seed=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); r=random.Random(seed)
F={'apart':lambda a,b:a-b if a>b else b,'most':lambda a,b:a if a>b else b,'pick':lambda a,b:b if a==b+1 else a}
S={'s0':lambda n:1 if n>100 else 3,'s1':lambda n:5 if n>100 else 2,'s2':lambda n:n if n<50 else 7}
D='''fn apart(a: usize, b: usize) -> usize { if (a > b) { return a - b; } else { unit }; return b; }
fn most(a: usize, b: usize) -> usize { if (a > b) { return a; } else { unit }; return b; }
fn pick(a: usize, b: usize) -> usize { if (b < usize(1000)) { unit } else { return a; }; if (a == b + usize(1)) { return b; } else { unit }; return a; }
fn s0(n: usize) -> usize { if (n > usize(100)) { return usize(1); } else { unit }; return usize(3); }
fn s1(n: usize) -> usize { if (n > usize(100)) { return usize(5); } else { unit }; return usize(2); }
fn s2(n: usize) -> usize { if (n < usize(50)) { return n; } else { unit }; return usize(7); }
fn big1(n: usize) -> usize { %s return s0(n); }
fn big2(n: usize) -> usize { %s return s1(n); }
'''%(' '.join(f'let v{k} = s{k%3}(n);' for k in range(8)),' '.join(f'let v{k} = big1(n);' for k in range(8)))
def E(d):
    if d==0 or r.random()<.15:
        k=r.randrange(5)
        if k<3: return f's{k}(n)',S[f's{k}']
        return ('big1(n)',S['s0']) if k==3 else ('v0',S['s1'])
    f=r.choice(list(F)); a,x=E(d-1); b,y=E(d-1); g=F[f]
    return f'{f}({a}, {b})',lambda n:g(x(n),y(n))
c=0
for i in range(n):
    e,g=E(r.randint(1,4)); vals=[5,49,60,101,500]
    pre=' '.join(f'let v{k} = big2(n);' for k in range(r.choice([1,6,60])))
    t=D+f'fn probe(n: usize) -> usize {{ {pre} return {e}; }}\nfn main() -> unit {{\n'+''.join(f'    let r{j} = probe(usize({v})); assert(r{j} == usize({g(v)}));\n' for j,v in enumerate(vals))+'}\n'
    with tempfile.TemporaryDirectory() as d:
        open(d+'/a.nl','w').write(t)
        q=subprocess.run([exe,'--emit-c17-to',d+'/a.c',d+'/a.nl'],capture_output=True,text=True)
        if q.returncode: print('REFUSED',i,q.stderr[:150]); c+=1; continue
        q=subprocess.run(['gcc-14','-std=c17','-O1','-Wall','-Wextra','-Werror',d+'/a.c','-o',d+'/a'],capture_output=True,text=True)
        if q.returncode or subprocess.run([d+'/a'],capture_output=True).returncode: print('WRONG',i,q.stderr[:200]); open(f'/tmp/m/i/w{seed}-{i}.nl','w').write(t)
print('done',n,'refused',c)
