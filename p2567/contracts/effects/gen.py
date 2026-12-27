import subprocess,os,itertools
T="sum Way { A, B(u8), C(u8) }\n"
# callee bodies over m: ref<write,Way>
W={
 'keep':'let x = read(m); unit',
 'other':'store(m, Way::A)',
 'readstore':'let x = read(m); store(m, x)',
 'replace2':'let x = replace(m, Way::A); store(m, x)',
 'replace3':'let x = replace(m, Way::A); let y = replace(m, x); unit',
 'swap2':'let t = Way::A; loan_write(t) { |q| swap(m, q); swap(m, q) }',
 'swapself':'swap(m, m)',
 'samevariant':'match read(m) { A => { unit }, B(x) => { store(m, Way::B(x)) }, C(x) => { unit } }',
 'inside':'match m { A => { unit }, B(v) => { store(v, u8(0)); unit }, C(v) => { unit } }',
 'inside-back':'match m { A => { unit }, B(v) => { let x = replace(v, u8(0)); store(v, x); unit }, C(v) => { unit } }',
 'loop-back':'let x = read(m); loop (i = u8(0)) { if (i >= u8(3)) { return unit; } else { unit }; store(m, Way::A); store(m, x); continue(i + u8(1)); }',
 'early':'let x = replace(m, Way::A); if (c) { store(m, x); return unit; } else { unit }; store(m, x)',
 'arm-back':'let x = read(m); if (c) { store(m, Way::A); store(m, x) } else { unit }',
 'arm-write':'if (c) { store(m, Way::A) } else { unit }',
 'nested':'g(m)',
}
CALLER={
 # a payload ref that lives across the call
 'payload-ref':'let w = Way::B(u8(5)); loan_write(w) { |m| match m { A => { unit }, B(v) => { f(m, true); store(v, u8(7)); unit }, C(v) => { unit } } }; unit',
 # a fact about the payload that was checked before the call
 'payload-fact':'let w = Way::B(d); loan_write(w) { |m| match m { A => { unit }, B(v) => { if (read(v) > u8(0)) { f(m, true); let q = u8(100) / read(v); unit } else { unit } }, C(v) => { unit } } }; unit',
 'variant':'let w = Way::B(u8(5)); loan_write(w) { |m| f(m, true) }; let q = match w { A => { u8(0) }, B(x) => { u8(100) / x }, C(x) => { u8(0) } }; unit',
}
def run(src,l):
    open('/dev/shm/e.nl','w').write(src)
    a=subprocess.run(['/tmp/m/sS','--check','/dev/shm/e.nl'],capture_output=True,text=True,env=dict(os.environ,NL_SUM=l,NL_LOG='1'))
    import re
    m=re.search(r'\)\[([^\]]*)\]',a.stderr);used='CALL f summary' in a.stderr
    return ('ok' if a.returncode==0 else (m.group(1) if m else str(a.returncode))),used
if __name__=='__main__':
  bad=0
  for cn,cb in CALLER.items():
    for wn,wb in W.items():
        src=T+('fn g(m: ref<write,Way>) -> unit { let x = replace(m, Way::A); store(m, x) }\n' if wn=='nested' else '')+f'fn f(m: ref<write,Way>, c: bool) -> unit {{ {wb} }}\nfn use(d: u8) -> unit {{ {cb} }}\nfn main() -> unit {{ use(u8(3)) }}\n'
        r={l:run(src,l) for l in('FF','11','10')}
        flag='<<< NEWLY ACCEPTED' if r['FF'][0]!='ok' and r['11'][0]=='ok' else ''
        bad+=bool(flag)
        if flag: open(f'bad-{cn}-{wn}.nl','w').write(src)
        if True: print(f"{cn:13}{wn:13}",'FF',r['FF'][0],'| 11',r['11'][0],'| forget-all',r['10'][0],flag,'' if r['11'][1] else '(no summary)')
  print('bad',bad)
