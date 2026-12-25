# self-contained function (frees everything) called k times, returning a value that depends on the choice
import re
O='/tmp/p/z'; s=open('/tmp/w/advisor-probes/compiler-32df9c81/ended/calls_5_ok.nl').read()
call='run(chance()); run(chance()); run(chance()); run(chance()); run(chance());  unit'
def w(n,t): open(f'{O}/{n}.nl','w').write(t)
base=s.replace(call,'CALLS')
ret={'unit':('unit',None,None),'bool':('bool','false','true'),'u8':('u8','u8(0)','VAL')}
for r in ('unit','boolchoice','boolfail','u8choice'):
  t=base
  if r!='unit':
    ty='u8' if r=='u8choice' else 'bool'
    z='u8(0)' if ty=='u8' else 'false'
    t=t.replace('fn run(c0: bool) -> unit','fn run(c0: bool) -> '+ty).replace('match try_allocate_one<Node>() { None => { unit }, Some(g) => { let OneBacking { allocation, raw } = g; let ah','match try_allocate_one<Node>() { None => { '+z+' }, Some(g) => { let OneBacking { allocation, raw } = g; let ah')
    res={'boolchoice':'c0','boolfail':'true','u8choice':'if (c0) { u8(1) } else { u8(2) }'}[r]
    t=t.replace('finalize_domain(d); unit }, }','finalize_domain(d); '+res+' }, }')
  for k in (1,4,5,8,16,32):
    for kind in ('ok','BAD'):
      u=t
      if kind=='BAD':
        if k!=5: continue
        u=u.replace('loan_read(d) { |z| remove(n0, z) };\n','')
      c=''.join(f'let r{i} = run(chance()); ' if r!='unit' else 'run(chance()); ' for i in range(k))
      w(f'{r}_{k:02}_{kind}',u.replace('CALLS',c+'unit'))
      if r=='boolchoice' and k in(5,8): w(f'boolguard_{k:02}_{kind}',u.replace('CALLS',''.join(f'if (run(chance())) {{ unit }} else {{ return unit; }}; ' for i in range(k))+'unit'))
