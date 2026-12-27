import subprocess,os
def run(s,mode='check'):
    open('/tmp/q.nl','w').write(s); os.system('rm -f /tmp/q.c')
    q=subprocess.run(['/tmp/b0/newlangc','--contracts='+mode,'--emit-c-library','/tmp/q','/tmp/q.nl'],capture_output=True,text=True,env={**os.environ,'OPS':'3','OPSA':'1'})
    if q.returncode: return (q.stdout+q.stderr).strip().split(': ',1)[-1][:150].replace('\n',' ')
    g=subprocess.run(['gcc-14','-std=gnu17','-c','/tmp/q.c','-o','/tmp/q.o'],capture_output=True,text=True); return 'ok' if not g.returncode else g.stderr[:200]
E='export(c) fn f(nonnull s: span<read,u8>, i: usize, p: bool, q: bool) -> u8 { '
for n,b in [('len in assert','assert(i < len(s)); read(element(s, i))'),
 ('arith in assert','let n = len(s); assert(n >= usize(2)); assert(i <= n - usize(2)); read(element(s, i + usize(1)))'),
 ('len + arith in assert','assert(len(s) >= usize(2)); assert(i <= len(s) - usize(2)); read(element(s, i + usize(1)))'),
 ('one assert with &&','assert(len(s) >= usize(2) && i <= len(s) - usize(2)); read(element(s, i + usize(1)))'),
 ('i + 1 < len, no guard for overflow (must be refused)','assert(i + usize(1) < len(s)); read(element(s, i))'),
 ('user call in assert (must be refused)','assert(lem(s)); u8(1)'),
 ('not, name','if (!p) { u8(1) } else { u8(2) }'),('not, and','if (!p && !q) { u8(1) } else { u8(2) }'),
 ('not, comparison gives a fact','if (!(i < len(s))) { return u8(0); } else { unit }; read(element(s, i))'),
 ('not, wrong way (must be refused)','if (!(i < len(s))) { read(element(s, i)) } else { u8(0) }'),
 ('not in assert','assert(!p); u8(0)'),('not of a number (must be refused)','if (!i) { u8(1) } else { u8(2) }'),('not not','if (!!p) { u8(1) } else { u8(2) }')]:
    s=E+b+' }\nfn lem(s: span<read,u8>) -> bool { true }\n'
    print(n,'|',run(s),'|',run(s,'assume'))
