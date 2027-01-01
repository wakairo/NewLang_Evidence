import re,subprocess,sys,glob
cc='/tmp/c/as-b/newlangc'
def ok(t):
    open('w.nl','w').write(t); r=subprocess.run([cc,'--check','w.nl'],capture_output=True,text=True); return r.returncode==0
W='read write ref span ptr Option None Some true false unit bool u8 u16 u32 u64 usize i8 i32 isize byte m32 uintptr Array HeapArray HeapPrefix Allocation Storage LifetimeDomain DomainParam loop if else match let fn return break continue assert len store element unchecked extern export c struct sum nonnull cstr move swap type own borrow in as Fresh region slot'.split()
print('usable as a parameter:',[w for w in W if ok(f'fn f({w}: u8) -> u8 {{ {w} }}\n')])
print('usable as a let:',[w for w in W if ok(f'fn f(zz: u8) -> u8 {{ let {w} = zz; {w} }}\n')])
b={}
for f in glob.glob('/tmp/trk/*.nl')+glob.glob('/tmp/pool/*.nl'):
    t=open(f,errors='replace').read(); d=set(re.findall(r'(?:struct|sum|type) (\w+)',t))
    for m in re.finditer(r'let (\w+)\s*(?:<[^=;]*>)?\s*\{([^}=]*)\}\s*=',t):
        if m[1] not in d: b.setdefault((m[1],' '.join(m[2].split())),f)
print(list(b.items())[:10])
