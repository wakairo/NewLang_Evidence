"""long.py NEWLANGC: one long construct of each kind, up to 60,000 nodes. No signal, no hang."""
import sys,os;sys.path.insert(0,'/tmp/m');from me import run
from concurrent.futures import ThreadPoolExecutor
M='fn main() -> unit { unit }\n';U='fn f(a: u32, b: bool) -> u32 { %s }\n'+M
S={
'add':lambda n:U%('a'+' + a'*n),'xor':lambda n:U%('a'+' ^ a'*n),'and':lambda n:U%('let c = b'+' && b'*n+'; a'),'or':lambda n:U%('let c = b'+' || b'*n+'; a'),
'eq':lambda n:U%('let c = a'+' == a'*n+'; a'),'field':lambda n:U%('let c = a'+'@x'*n+'; a'),'field2':lambda n:U%('let c = a'+'.x'*n+'; a'),
'elseif':lambda n:U%(''.join(f'if (a == u32({i})) {{ a }} else ' for i in range(n))+'{ a }'),
'elseblock':lambda n:U%('{ '*n+'a'+' }'*n),'call':lambda n:U%('g('*n+'a'+')'*n),'paren':lambda n:U%('('*n+'a'+')'*n),'neg':lambda n:U%('-'*n+'a'),'not':lambda n:U%('let c = '+'!'*n+'b; a'),
'type':lambda n:'fn f(a: '+'Option<'*n+'u8'+'>'*n+') -> u8 { u8(1) }\n'+M,'args':lambda n:U%('g('+','.join('a'*n)+')'),
'stmts':lambda n:U%('unit; '*n+'a'),'lets':lambda n:U%(''.join(f'let c{i} = a; ' for i in range(n))+'a'),'ifs':lambda n:U%('if (b) { return a; } else { unit }; '*n+'a'),'params':lambda n:'fn f('+','.join(f'a{i}: u8' for i in range(n))+') -> u8 { a0 }\n'+M,
'fields':lambda n:'struct S { '+','.join(f'a{i}: u8' for i in range(n))+' }\n'+M,'variants':lambda n:'sum S { '+','.join(f'a{i}' for i in range(n))+' }\n'+M,
'structs':lambda n:''.join(f'struct S{i} {{ a: u8, b: u8 }}\n' for i in range(n))+M,'sums':lambda n:''.join(f'sum S{i} {{ A(u8), B }}\n' for i in range(n))+M,
'chain':lambda n:''.join(f'struct S{i} {{ a: {"u8" if not i else "S%d"%(i-1)}, b: u8 }}\n' for i in range(n))+M,
'arms':lambda n:'sum S { A, B }\nfn f(s: S) -> u8 { match (s) { '+' '.join('A => { u8(1) }' for _ in range(n))+' } }\n'+M,
'loops':lambda n:U%('loop (i = a) { break unit; }; '*n+'a'),'array':lambda n:U%('let c = Array<u8,%d>('%n+','.join(['u8(1)']*n)+'); a'),
'externs':lambda n:'extern(c) type T;\n'+''.join(f'unchecked extern(c) fn e{i}(a: ref<write,T>) -> u8;\n' for i in range(n))+M,
'reads':lambda n:U%('read('*n+'a'+')'*n),'semicalls':lambda n:'fn g(a: u32) -> u32 { a }\n'+U%('g(a); '*n+'a'),
'chainfn':lambda n:''.join(f'fn f{i}(a: u8) -> u8 {{ f{i+1}(a) }}\n' for i in range(n))+f'fn f{n}(a: u8) -> u8 {{ a }}\n'+M,
}
os.makedirs('/tmp/m/lg',exist_ok=True)
J=[(k,n) for k in S for n in (100,1000,8000,30000)]
def one(j):
    f=f'/tmp/m/lg/{j[0]}{j[1]}.nl';open(f,'w').write(S[j[0]](j[1]));return run(sys.argv[1],f,limit=60)
with ThreadPoolExecutor(4) as x:
    last=None
    for j,r in zip(J,x.map(one,J)):
        bad=r['rc'] not in(0,1,2,3,4,5) or r['s']>5
        if last!=j[0]: print('\n'+j[0],end=': '); last=j[0]
        print(j[1],'BAD' if bad else '',r['rc'],r['code'],r['s'],r['mb'],end=' | ')
