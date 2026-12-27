import subprocess,sys
H='''sum Mode { Off, On(usize) }
struct K { v: usize, w: usize }
struct S { b: usize, e: K }
struct P { a: usize, b: usize }
fn off(p: ref<write,S>) -> unit { store(p@e, K { v: usize(0), w: usize(0) }) }
fn on(p: ref<write,S>, v: usize) -> unit { let z = p@e; store(z@v, v) }
fn moff(p: ref<write,Mode>) -> unit { store(p, Mode::Off) }
fn mon(p: ref<write,Mode>, v: usize) -> unit { store(p, Mode::On(v)) }
fn whole(p: ref<write,S>, n: usize) -> unit { store(p, S { b: n, e: K { v: usize(0), w: usize(0) } }) }
fn setb(p: ref<write,S>, n: usize) -> unit { store(p@b, n) }
'''
g=lambda ty,body:H+'fn f(t: span<write,%s>, i: usize, j: usize, n: usize) -> usize { if (i < len(t)) { if (j < len(t)) { let q = element(t, j); let p = element(t, i); %s } else { usize(1) } } else { usize(1) } }\nfn main() -> unit { unit }\n'%(ty,body)
C={}
EXT='''unchecked extern(c) fn poke(p: span<write,u32>) -> unit;
unchecked extern(c) fn pok1(p: ref<write,u32>) -> unit;
unchecked extern(c) fn look(p: span<read,u32>) -> u32;
'''
def gm(ty,body):
    x=g(ty,body); h,t=x.split('fn f(t: span<write,Mode>, i: usize, j: usize, n: usize) -> usize { ')
    return h+'fn f(c: Mode, d: Mode, i: usize, j: usize, n: usize) -> unit { let a = Array<Mode,2>{c, d}; loan_write(a) { |lw| let t = array_span(lw); let r = '+t.replace(' }\nfn main','; unit } }\nfn main')
B='let old = read(q@b); if (old != usize(0)) { %s; let now = read(q@b); usize(20) / now } else { usize(3) }'
for n,w in {'+tag':'store(p@e, K { v: n, w: usize(0) })','+tagon':'store(p@e, K { v: n, w: n })','+calloff':'off(p)','+callon':'on(p, n)','+rep':'let z = replace(p@e, K { v: n, w: usize(0) })','whole':'whole(p, n)','setb':'setb(p, n)','setbsame':'setb(q, n)',
 '+armtag':'if (n < usize(3)) { store(p@e, K { v: n, w: usize(0) }); unit } else { unit }','+looptag':'loop (k = usize(0)) { if (k < n) { store(p@e, K { v: k, w: k }); continue(k + usize(1)); } else { break unit; } }',
 'loopb':'loop (k = usize(0)) { if (k < n) { store(p@b, k); continue(k + usize(1)); } else { break unit; } }',
 'nestloop':'loop (k = usize(0)) { if (k < n) { let z = loop (m = usize(0)) { if (m < n) { store(p@b, m); continue(m + usize(1)); } else { break unit; } }; continue(k + usize(1)); } else { break unit; } }',
 '+nestloope':'loop (k = usize(0)) { if (k < n) { let z = loop (m = usize(0)) { if (m < n) { store(p@e, K { v: n, w: usize(0) }); continue(m + usize(1)); } else { break unit; } }; continue(k + usize(1)); } else { break unit; } }',
 '+early':'if (n < usize(3)) { store(p@b, n); return usize(9); } else { unit }',
 'early2':'if (n < usize(3)) { store(p@b, n); unit } else { return usize(9); }',
 }.items(): C[n]=g('S',B%w)
M='let m = read(q); match m { Off => { usize(1) }, On(v) => { if (v != usize(0)) { %s; let k = read(q); match k { Off => { %s }, On(u) => { usize(20) / u }, } } else { usize(4) } }, }'
for n,w in {'?m-none':'unit','m-on':'store(p, Mode::On(n))','m-callon':'mon(p, n)','m-whole':'let z = replace(p, Mode::On(n))'}.items(): C[n]=gm('Mode',M%(w,'usize(1)'))
C['m-off0']=gm('Mode',M%('moff(p)','usize(1) / usize(0)'))
for n,w in {'swap':'let x = read(p); store(q, x)','?swapb':'let x = read(p@b); if (x == usize(0)) { return usize(1); } else { unit }; let x0 = read(p); store(q, x0)','other-read':'store(q@b, usize(0)); let z = read(p@b)',
  'two':'store(q@a, n); store(p@b, n); store(q@a, n)','+two':'store(q@a, n); store(p@a, n)','index': 'unit'}.items(): C[n]=g('P',B%w)
for n,w in {'poke':'poke(t)','pok1':'pok1(p)','+none':'unit','store':'store(p, u32(0))'}.items(): C[n]=(EXT if 'pok' in w else '')+g('u32',B%w).replace('q@b','q').replace('old != usize','old != u32').replace('usize(20) / now','let z = u32(20) / now; usize(1)')
C['+index']=C.pop('index')
C['k']=g('P','let old = read(q@b); if (old != usize(0)) { let r = element(t, n - n); let now = read(r@b); usize(20) / now } else { usize(3) }')
C['idx']=g('P','if (n < len(t)) { let r = element(t, n); let old = read(q@b); if (old != usize(0)) { let now = read(r@b); usize(20) / now } else { usize(3) } } else { usize(2) }')
C['?idxeq']=g('P','if (n < len(t)) { if (n == j) { let r = element(t, n); let old = read(q@b); if (old != usize(0)) { let now = read(r@b); usize(20) / now } else { usize(3) } } else { usize(2) } } else { usize(2) }')
if __name__=='__main__':
  for n,s in C.items():
    o=[]
    for e in sys.argv[1:]:
      open('z.nl','w').write(s); q=subprocess.run([e,'--check','z.nl'],capture_output=True,text=True)
      c=subprocess.run([e,'z.nl'],capture_output=True,text=True).returncode if not q.returncode else ''
      o.append('OK%s'%(' NOC' if c else '') if not q.returncode else q.stderr.split('[')[1].split(']')[0]+' '+q.stderr.split(':')[1]+' '+q.stderr.split(']: ')[1].split('\n')[0][:50])
    bad=(n[0]=='+')!=(o[-1]=='OK') and n[0]!='?'
    print('!!' if bad else '  ',n,o)
