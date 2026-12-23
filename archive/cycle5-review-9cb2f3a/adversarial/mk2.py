import sys; sys.argv.append('x')
from mk import *
import mk
neg={};pos={}
W='struct W { l: ptr<Node>, k: u8 }\n'; V='sum V { N, L(ptr<Node>) }\n'
use=lambda z,l='life': f'let x = {rd(z,l)}; '
base=lambda decl,b: S+decl+F('let life = lifetime_domain(); '+alloc(0,b+f'{free(0,"life",False)}unit',dom=False,life='life')+'; finalize_domain(life); unit')+M
inner=lambda some,none: alloc(1,some,none,dom=False,life='life')
neg['ptr-var-store-then-use']=base('',f'let last = p0; {inner(f"loan_write(last) {{ |r| store(r, p1) }}; {free(1,chr(108)+chr(105)+chr(102)+chr(101),False)}unit","unit")}; {use("last")}')
fr=free(1,'life',False)
neg['ptr-var-loop']=base('',f'let last = p0; '+loop(f'{use("last")}{inner(f"loan_write(last) {{ |r| store(r, p1) }}; {fr}unit","unit")};')+'; ')
neg['ptr-var-loop-carry']=base('',f'loop (i = usize(0), last = p0) {{ if (i < n) {{ {use("last")}let nx = {inner(fr+"p1","p0")}; continue(i + usize(1), nx); }} else {{ break unit; }} }}; ')
neg['ptr-match-result']=base('',f'let q = {inner(fr+"p1","p0")}; {use("q")}')
neg['ptr-match-result-realloc']=base('',f'let q = {inner(fr+"p1","p0")}; {inner(use("q")+fr+"unit","unit")}; ')
pos['ptr-match-result-same']=base('',f'let q = {inner(fr+"p0","p0")}; {use("q")}')
pos['ptr-match-result-copy']=base('',f'let q = {inner(fr+"p1","p0")}; let q2 = q; ')
neg['ptr-if']=base('',f'{inner(f"let q = if (n == usize(3)) {{ p1 }} else {{ p0 }}; {fr}{use(chr(113))}unit","unit")}; ')
pos['ptr-if']=base('',f'{inner(f"let q = if (n == usize(3)) {{ p1 }} else {{ p0 }}; {use(chr(113))}{fr}unit","unit")}; ')
for c,mkv in (('W',lambda p:f'W {{ l: {p}, k: u8(1) }}'),):
    neg['struct-var']=base(W,f'let last = {mkv("p0")}; {inner(f"loan_write(last) {{ |r| store(r, {mkv(chr(112)+chr(49))}) }}; {fr}unit","unit")}; let q = last@l; {use("q")}')
    neg['struct-result']=base(W,f'let w = {inner(fr+mkv("p1"),mkv("p0"))}; let q = w@l; {use("q")}')
    neg['struct-result-realloc']=base(W,f'let w = {inner(fr+mkv("p1"),mkv("p0"))}; let q = w@l; {inner(use("q")+fr+"unit","unit")}; ')
    neg['struct-loop-realloc']=base(W,f'let last = {mkv("p0")}; '+loop(f'{inner(f"let q = last@l; {use(chr(113))}loan_write(last) {{ |r| store(r, {mkv(chr(112)+chr(49))}) }}; {fr}unit","unit")};')+'; ')
neg['sum-result-realloc']=base(V,f'let w = {inner(fr+"V::L(p1)","V::N")}; {inner("match w { N => { unit }, L(q) => { "+use("q")+"unit }, }; "+fr+"unit","unit")}; ')
neg['sum-var-loop']=base(V,f'let last = V::N; '+loop(f'{inner("match last { N => { unit }, L(q) => { "+use("q")+"unit }, }; loan_write(last) { |r| store(r, V::L(p1)) }; "+fr+"unit","unit")};')+'; ')
neg['fn-ptr']=S+f'fn h(a: ptr<Node>, s: ref<read, LifetimeDomain>) -> ptr<Node> {{ a }}\n'+F('let life = lifetime_domain(); '+alloc(0,f'let q = loan_read(life) {{ |s| h(p0, s) }}; {free(0,"life",False)}{use("q")}unit',dom=False,life='life')+'; finalize_domain(life); unit')+M
neg['array-ptr']=base('',f'let last = Array<ptr<Node>, 2>{{p0, p0}}; {inner(f"store(element(array_span(last), usize(1)), p1); {fr}unit","unit")}; let q = read(element(array_span(last), usize(1))); {use("q")}')
# heap node holding a ptr
HN='struct Hold { l: ptr<Node>, k: u8 }\n'
neg['heap-hold-ptr']=S+HN+F('let life = lifetime_domain(); '+alloc(0,'match try_allocate_one<Hold>() { None => { '+free(0,'life',False)+'unit }, Some(h) => { let OneBacking { allocation, raw } = h; let ah = allocation; let vh = into_slot<Hold>(raw); let ph = loan_read(life) { |s| initialize(vh, Hold { l: p0, k: u8(1) }, s) }; '+free(0,'life',False)+'let q = '+rd('ph','life','l')+'; '+use('q')+'let eh = loan_exclusive_read(life) { |z| destroy(ph, z) }; let fh = erase_slot<Hold>(eh); deallocate(ah, fh); unit }, }',dom=False,life='life')+'; finalize_domain(life); unit')+M
pos['heap-hold-ptr']=S+HN+F('let life = lifetime_domain(); '+alloc(0,'match try_allocate_one<Hold>() { None => { unit }, Some(h) => { let OneBacking { allocation, raw } = h; let ah = allocation; let vh = into_slot<Hold>(raw); let ph = loan_read(life) { |s| initialize(vh, Hold { l: p0, k: u8(1) }, s) }; let q = '+rd('ph','life','l')+'; '+use('q')+'let eh = loan_exclusive_read(life) { |z| destroy(ph, z) }; let fh = erase_slot<Hold>(eh); deallocate(ah, fh); unit }, }; '+free(0,'life',False)+'unit',dom=False,life='life')+'; finalize_domain(life); unit')+M
mk.neg=neg; mk.pos=pos
src=open('mk.py').read().split("if __name__=='__main__':")[1]
import textwrap; exec(textwrap.dedent(src))
