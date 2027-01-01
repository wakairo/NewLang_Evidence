"""parts_neg.py CAND...: a function that takes ptr and Allocation apart, with one Domain, and selects. Calls that mix the parts, and definitions whose
edges assume different pairs, must be refused; the control of each passes."""
import sys,subprocess,os
H='''struct Page { no: u8 }
struct Keep { at: ptr<Page>, mem: Allocation }
struct Full { at: ptr<Page>, mem: Allocation, life: LifetimeDomain }
sum Side { Left, Right, }
fn side(c: bool) -> Side { if (c) { Side::Left } else { Side::Right } }
fn main() -> unit { unit }
'''
E='{ let g8 = loan_exclusive_read(%s) { |w| destroy(%s, w) }; deallocate(%s, erase_slot<Page>(g8)); }; '
OUT='let Keep { at, mem } = k; Full { at: at, mem: mem, life: life }'
def fn(sel,extra='',pre='',out=OUT): return f'fn f(pa: ptr<Page>, ma: Allocation, pb: ptr<Page>, mb: Allocation, life: LifetimeDomain{extra}, c: bool) -> Full {{ {pre}let k = {sel}; {out} }}\n'
def go(call,doms='let life = lifetime_domain(); ',lb='life',fin='',use='back',none='finalize_domain(life); '):
    return ('export(c) fn go(c: bool) -> u8 { '+doms+'match try_allocate_one<Page>() { None => { '+none+'u8(0) }, Some(ga) => { let OneBacking { allocation: ma, raw: ra } = ga; let ta = into_slot<Page>(ra); let pa = loan_read(life) { |s| initialize(ta, Page { no: u8(2) }, s) }; match try_allocate_one<Page>() { None => { '
     +E%('life','pa','ma')+none+'u8(1) }, Some(gb) => { let OneBacking { allocation: mb, raw: rb } = gb; let tb = into_slot<Page>(rb); let pb = loan_read('+lb+') { |s| initialize(tb, Page { no: u8(3) }, s) }; let r = '+call+'; '+fin
     +'let Full { at, mem, life: back } = r; let v = loan_read(back) { |s| let x = ref_from_ptr(read, at, s); read(x@no) }; '+E%('back','at','mem')+'finalize_domain(back); v }, } }, } }\n')
A,B='Keep { at: pa, mem: ma }','Keep { at: pb, mem: mb }'; X,Y='Keep { at: pa, mem: mb }','Keep { at: pb, mem: ma }'
ea,eb=E%('life','pa','ma'),E%('life','pb','mb'); xa,xb=E%('life','pa','mb'),E%('life','pb','ma')
ways={'if':'if (c) { %s } else { %s }','match':'match side(c) { Left => { %s }, Right => { %s }, }','alloc':'match try_allocate_one<u8>() { None => { %s }, Some(g) => { let OneBacking { allocation, raw } = g; deallocate(allocation, raw); %s }, }'}
RIGHT='f(pa, ma, pb, mb, life, c)'
T=[]
for w,s in ways.items():
    ok=fn(s%(eb+A,ea+B)); one=fn(s%(A,A),pre=eb)
    T+=[(w,'control two',1,ok+go(RIGHT)),(w,'control one',1,one+go(RIGHT)),
     (w,'call mixes allocations',0,ok+go('f(pa, mb, pb, ma, life, c)')),(w,'call mixes, one',0,one+go('f(pa, mb, pb, ma, life, c)')),
     (w,'edges assume other pairs',0,fn(s%(eb+A,xa+Y))+go(RIGHT)),(w,'edges assume other pairs, uncalled',0,fn(s%(eb+A,xa+Y))),
     (w,'mixed package',0,fn(s%(X,X),pre='')+go(RIGHT)),(w,'mixed both',0,fn(s%(xb+X,xa+Y))+go(RIGHT)),
     (w,'one is left, uncalled',0,fn(s%(A,B))),(w,'one is left',0,fn(s%(A,B))+go(RIGHT)),
     (w,'pb under another Domain',0,ok+go(RIGHT,'let life = lifetime_domain(); let other = lifetime_domain(); ','other','finalize_domain(other); ',none='finalize_domain(life); finalize_domain(other); ')),
     (w,'the other Domain is handed over',0,one+go('f(pa, ma, pb, mb, other, c)','let life = lifetime_domain(); let other = lifetime_domain(); ','life','finalize_domain(life); ',none='finalize_domain(life); finalize_domain(other); ')),
     (w,'handed on untouched, other Domain',0,'fn f(pa: ptr<Page>, ma: Allocation, life: LifetimeDomain, c: bool) -> Full { let k = '+s%(A,A)+'; '+OUT+' }\n'+go('{ '+E%('life','pb','mb')+'f(pa, ma, other, c) }','let life = lifetime_domain(); let other = lifetime_domain(); ','life','finalize_domain(life); ',none='finalize_domain(life); finalize_domain(other); ')),
     (w,'handed on untouched, other Allocation',0,'fn f(pa: ptr<Page>, ma: Allocation, life: LifetimeDomain, c: bool) -> Full { let k = '+s%(A,A)+'; '+OUT+' }\n'+go('{ '+E%('life','pb','ma')+'f(pa, mb, life, c) }')),
     (w,'control untouched',1,'fn f(pa: ptr<Page>, ma: Allocation, life: LifetimeDomain, c: bool) -> Full { let k = '+s%(A,A)+'; '+OUT+' }\n'+go('{ '+E%('life','pb','mb')+'f(pa, ma, life, c) }')),
     (w,'pointer from before',0,'fn f(pa: ptr<Page>, ma: Allocation, life: LifetimeDomain, c: bool) -> Full { let k = '+s%(A,A)+'; '+OUT+' }\n'+go('{ '+E%('life','pb','mb')+'let g7 = loan_exclusive_read(life) { |w| destroy(pa, w) }; let pc = loan_read(life) { |s| initialize(g7, Page { no: u8(9) }, s) }; f(pa, ma, life, c) }')),
    ]
for w,n,want,body in T:
    open('/tmp/pn.nl','w').write(H+body); row=[]
    for k in sys.argv[1:]:
        r=[subprocess.run([k,*m,'/tmp/pn.nl'],capture_output=True,text=True) for m in(['--check'],['--emit-c-library','/tmp/pn'])]
        code=(r[0].stderr.split('[')+[''])[1].split(']')[0]; flag='' if (r[0].returncode==0)==bool(want) and (r[1].returncode==0)==(r[0].returncode==0) else ' <<<'
        if 'uncalled' in n and r[0].returncode==0==r[1].returncode: pass
        row.append(f'{r[0].returncode}{r[1].returncode} {code}{flag}')
    print(f'{w:6}{n:40}',' | '.join(row))
