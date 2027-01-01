"""受けた ptr の持ち主を作り直して返す形（#2662、第33回）。使い方: remake.py NEWLANGC...。--check とCの生成だけ。"""
import subprocess,sys,re,tempfile,os
D=tempfile.mkdtemp()
PRE='''struct Keep { at: ptr<u8>, mem: Allocation, life: LifetimeDomain }
sum Slot { Empty, Full(Keep), }
fn open(v: u8) -> Slot { match try_allocate_one<u8>() { None => { Slot::Empty }, Some(g) => { let OneBacking { allocation: al, raw: rw } = g; let se = into_slot<u8>(rw); let li = lifetime_domain(); let pt = loan_read(li) { |s| initialize(se, v, s) }; Slot::Full(Keep { at: pt, mem: al, life: li }) }, } }
fn fin(o: Keep) -> unit { let Keep { at, mem, life } = o; let e = loan_exclusive_read(life) { |z| destroy(at, z) }; let r = erase_slot<u8>(e); finalize_domain(life); deallocate(mem, r) }
fn close(s: Slot) -> unit { match s { Empty => { unit }, Full(k) => { fin(k) }, } }
'''
T='let Keep { at, mem, life } = z; let e = loan_exclusive_read(life) { |x| destroy(at, x) }; '
OP={'同じ場所に作り直す':T+'let n = loan_read(life) { |s| initialize(e, u8(3), s) }; @Keep { at: n, mem: mem, life: life }%',
'枠を取り直す':T+'let r = erase_slot<u8>(e); let p = into_slot<u8>(r); let n = loan_read(life) { |s| initialize(p, u8(3), s) }; @Keep { at: n, mem: mem, life: life }%',
'Domainを取り替える':T+'finalize_domain(life); let l = lifetime_domain(); let n = loan_read(l) { |s| initialize(e, u8(3), s) }; @Keep { at: n, mem: mem, life: l }%',
'古い ptr を返す（誤り）':T+'let n = loan_read(life) { |s| initialize(e, u8(3), s) }; @Keep { at: at, mem: mem, life: life }%',
'古い Domain を返す（誤り）':T+'let l = lifetime_domain(); let n = loan_read(l) { |s| initialize(e, u8(3), s) }; finalize_domain(l); @Keep { at: n, mem: mem, life: life }%',
'条件つきで終える':'if (p) { fin(z); Slot::Empty } else { Slot::Full(z) }',
'条件つきで作り直す':'if (p) { '+T+'let n = loan_read(life) { |s| initialize(e, u8(3), s) }; Slot::Full(Keep { at: n, mem: mem, life: life }) } else { Slot::Full(z) }'}
go=lambda m:'export(c) fn go(p: bool) -> unit { let a = open(u8(1)); '+m+' let m = u8(1); close(k) }\n'
def ask(N,s):
    f=D+'/x.nl'; open(f,'w').write(s); o=[]
    for a in(['--check'],['--emit-c-library',D+'/x']):
        r=subprocess.run([N,*a,f],capture_output=True,text=True); m=re.search(r'\[([A-Z0-9-]+)\]',r.stderr+r.stdout); o.append('通る' if not r.returncode else m[1] if m else str(r.returncode))
    return ' / '.join(o)
for n,o in OP.items():
    arm=o.replace('@','Slot::Full(').replace('%',')'); P={'match（関数の中）':PRE+f'fn step(s: Slot, p: bool) -> Slot {{ match s {{ Empty => {{ Slot::Empty }}, Full(z) => {{ {arm} }}, }} }}\n'+go('let k = step(a, p);'),
      'match（その場）':PRE+go(f'let k = match a {{ Empty => {{ Slot::Empty }}, Full(z) => {{ {arm} }}, }};')}
    if '@' in o: P['match なしの関数']=PRE+f'fn re(z: Keep) -> Keep {{ {o.replace("@","").replace("%","")} }}\nexport(c) fn go(p: bool) -> unit {{ match open(u8(1)) {{ Empty => {{ unit }}, Full(z) => {{ fin(re(z)) }}, }} }}\n'
    for k,s in P.items(): print(n,'|',k,'|',' | '.join(ask(N,s) for N in sys.argv[1:]))
