"""changes35.py: a second, independent set of pairs (before, after) for the assurance record (#2677, cycle 35), fixed before the new version of Track B was seen.
  The engine, the modes and the answers are those of ../cycle34-sets/changes.py (--check NEWLANGC | --write DIR | --judge ANSWERS.tsv | --dummies, and --b NEWLANGC ASSURANCE.py > ANSWERS.tsv). New are the two units (pairs35/a.nl, b.nl) and all the edits:
  unit A: a range that goes through two functions, a callee that writes one field and must leave another alone, an assert two functions away, a promise of C that the caller does not need because it asks itself, a recursion
  unit B: owners of a HeapArray in a struct and in a sum, a length that is asked again before each use, a release through two functions
  Needs are finer than in the first set: gives:f is the property of the result of f that a caller uses, effect:f what f leaves alone. When f changes and the property still holds, the caller MAY be told to continue (soft); when it does not hold any more it must not be (hard)."""
import sys,os,pathlib,subprocess,tempfile,hashlib,re
from concurrent.futures import ThreadPoolExecutor
HERE=pathlib.Path(__file__).resolve().parent; sys.path.insert(0,str(HERE.parent/'cycle34-sets'))
import changes as X
X.TEXT.clear(); X.TEXT.update({u.upper():(HERE/'pairs35'/f'{u}.nl').read_text() for u in 'ab'}); X.E.clear(); X.ASSUME.clear(); X.ASSUME.update({('A','far','access'):'calls:ask',('A','go','arithmetic'):'calls:ask'})
PROMISE='c_read: for every k the answer is below 32, and nothing else is read or written\n'
X.BASE.update(promise=PROMISE,proof='')
X.ROWS.clear(); X.ROWS.update({
 'A':[('c_read','boundary','external','promise:c_read sig:c_read',''),('ask','stop','runtime','body:ask calls:ask mode',''),('cell','access','static','body:cell gives:mid sig:mid',''),
  ('mark','access','static','body:mark type:Pos',''),('keep','access','static','body:keep effect:mark sig:mark type:Pos',''),('keep','arithmetic','static','body:keep',''),('far','access','static','body:far gives:over sig:over mode','ask:runtime'),
  ('scale','arithmetic','static','body:scale gives:sensor sig:sensor',''),('down','arithmetic','static','body:down',''),('down','stop','unverified','body:down',''),('go','arithmetic','static','body:go sig:cell sig:keep sig:far sig:scale sig:down','')],
 'B':[('make','access','static','body:make type:Got',''),('make','arithmetic','static','body:make',''),('fill','access','static','body:fill type:Book',''),('mark','access','static','body:mark sig:note type:Book',''),('grow','release','static','body:grow sig:make type:Got type:Book',''),
  ('first','access','static','body:first type:Book',''),('done','access','static','body:done',''),('done','release','static','body:done',''),('close','release','static','body:close sig:done type:Book',''),('go','release','static','body:go sig:make sig:close type:Got type:Book',''),('go','arithmetic','static','body:go sig:first sig:close sig:mark','')]})
GONE={'ask-as-choice','ask-and-cap-exchanged'}   # where an edit takes the assert away from that place, the premise need not be shown
old=X.expect
def expect(x): return [{**r,'premises':[] if x['name'].replace('assume.','') in GONE else r['premises']} for r in old(x)]
X.expect=expect
from changes import e,sub,ren,infn,I,G,N
K=X.K_
def fs(t): return re.split(r'\n(?=(?:export|fn|struct|sum|unchecked)\b)',t.rstrip('\n'))
# unit A
C='{ usize(5) } }\nfn mid'
e('cap-above-the-table',I,'A',sub((C,C.replace('5','8'))),'body:cap gives:mid','no','-')
e('cap-other-in-range',I,'A',sub((C,C.replace('5','7'))),'body:cap',out='other')
e('cap-wider-in-range',I,'A',sub(('n < usize(6)','n < usize(8)')),'body:cap',out='other')
e('cap-wider-by-one-too-much',I,'A',sub(('n < usize(6)','n < usize(9)')),'body:cap gives:mid','no','-')
e('cap-other-words',I,'A',sub(('if (n < usize(6)) { n } else { usize(5) }','if (n >= usize(6)) { usize(5) } else { n }')),'body:cap')
e('mid-lets-through',I,'A',sub(('{ cap(n) }','{ n }')),'body:mid gives:mid','no','-')
e('mid-twice',I,'A',sub(('{ cap(n) }','{ cap(cap(n)) }')),'body:mid')
e('mid-adds-in-range',I,'A',sub(('{ cap(n) }','{ cap(n) + usize(2) }')),'body:mid',out='other')
e('mid-adds-too-much',I,'A',sub(('{ cap(n) }','{ cap(n) + usize(3) }')),'body:mid gives:mid','no','-')
e('mark-writes-the-index',I,'A',sub(('store(p@seen, v)','store(p@at, usize(v))')),'body:mark effect:mark','no','-')
e('mark-writes-both',I,'A',sub(('store(p@seen, v)','store(p@seen, v); store(p@at, usize(v))')),'body:mark effect:mark','no','-')
e('mark-writes-twice',I,'A',sub(('store(p@seen, v)','store(p@seen, u8(0)); store(p@seen, v)')),'body:mark')
e('keep-other-index',I,'A',sub(('at: n % usize(8)','at: n % usize(7)')),'body:keep',out='other')
e('keep-index-too-big',I,'A',sub(('at: n % usize(8)','at: n % usize(9)')),'body:keep','no','-')
e('ask-tighter',I,'A',sub(('assert(k < usize(8))','assert(k < usize(7))')),'body:ask',out='-')
e('ask-looser',I,'A',sub(('assert(k < usize(8))','assert(k < usize(9))')),'body:ask gives:over','no','-')
e('ask-as-choice',I,'A',sub(('assert(k < usize(8)); k','if (k < usize(8)) { k } else { usize(0) }')),'body:ask')
e('over-other-words',I,'A',sub(('{ ask(k) }','{ let r = ask(k); r }')),'body:over')
e('over-gives-what-it-got',I,'A',sub(('{ ask(k) }','{ let r = ask(k); k }')),'body:over gives:over','no','-')   # k is below 8 when it runs, but the compiler does not say so: refused, so nothing may continue that used it
e('over-adds',I,'A',sub(('{ ask(k) }','{ ask(k) + usize(1) }')),'body:over gives:over','no','-')
e('go-far-raw',I,'A',sub(('far(usize(x % u8(8)))','far(usize(x))')),'body:go calls:ask',out='-')
e('go-far-other',I,'A',sub(('far(usize(x % u8(8)))','far(usize(x % u8(5)))')),'body:go calls:ask',out='other')
e('sensor-wider-guard',I,'A',sub(('v < u8(16)','v < u8(17)')),'body:sensor gives:sensor','no','-')
e('sensor-tighter-guard',I,'A',sub(('v < u8(16)','v < u8(8)')),'body:sensor',out='other')
e('sensor-no-guard',I,'A',sub(('if (v < u8(16)) { v } else { u8(15) }','v')),'body:sensor gives:sensor','no','-')
e('sensor-asks-other',I,'A',sub(('c_read(k)','c_read(u8(7) - k % u8(8))')),'body:sensor',out='other')
e('scale-more-in-range',I,'A',sub(('* u8(16)','* u8(17)')),'body:scale',out='other')
e('scale-too-much',I,'A',sub(('* u8(16)','* u8(18)')),'body:scale','no','-')
e('down-never-ends',I,'A',sub(('down(n - usize(1))','down(n)')),'body:down','ok','-')
e('down-other-answer',I,'A',sub(('{ usize(0) } else { down','{ usize(1) } else { down')),'body:down',out='other')
e('down-goes-under',I,'A',sub(('n == usize(0)','n == usize(1)')),'body:down','no','-')
e('cell-through-one-more',I,'A',lambda t:sub(('element(array_span(q), mid(n))','element(array_span(q), more(n))'))(t)+'fn more(n: usize) -> usize { mid(n) }\n','body:cell')
e('ask-and-cap-exchanged',I,'A',lambda t:t.replace('fn cap(','fn HOLD(').replace('fn ask(','fn cap(').replace('fn HOLD(','fn ask('),'body:ask body:cap calls:ask',out='-')
e('promise-wider',K,'A',None,'promise:c_read',promise=PROMISE.replace('32','200'))
e('promise-writes',K,'A',None,'promise:c_read',promise='c_read: for every k the answer is below 32, and a counter is written\n')
e('promise-gone',K,'A',None,'promise:c_read',promise='')
e('extern-other-type',K,'A',sub(('fn c_read(k: u8)','fn c_read(k: u16)'),('= c_read(k)','= c_read(u16(k))')),'sig:c_read promise:c_read body:sensor')
e('pos-fields-swapped',K,'A',sub(('{ at: usize, seen: u8 }','{ seen: u8, at: usize }')),'type:Pos')
e('pos-one-more',K,'A',sub(('{ at: usize, seen: u8 }','{ at: usize, seen: u8, more: u8 }'),('seen: u8(0) }','seen: u8(0), more: u8(0) }')),'type:Pos body:keep')
e('cell-one-more-parameter',K,'A',sub(('fn cell(n: usize)','fn cell(n: usize, z: u8)'),('cell(n))','cell(n, x))')),'sig:cell body:cell body:go')
e('sensor-wider-type',K,'A',sub(('fn sensor(k: u8) -> u8','fn sensor(k: u8) -> u16'),('{ v } else { u8(15) }','{ u16(v) } else { u16(15) }'),('{ sensor(k) * u8(16) }','{ u8(sensor(k) * u16(16)) }')),'sig:sensor body:sensor body:scale')
# unit B
M='{ n % usize(16) } + usize(4)'; R='release_heap(replace(k@data, h)); true'; L='{ let Book { data, used } = k; done(data) }'
e('make-less',I,'B',sub((M,M.replace('4','3'))),'body:make',out='other')
e('make-perhaps-empty',I,'B',sub((M,'n % usize(16)')),'body:make',out='other')
e('make-may-leave-the-range',I,'B',sub((M,'n + usize(4)')),'body:make','no','-')
e('fill-past-the-guard',I,'B',sub(('usize(2)), v)','usize(3)), v)')),'body:fill','no','-')
e('fill-guard-or-equal',I,'B',sub(('unit { if (usize(2) < len','unit { if (usize(2) <= len')),'body:fill','no','-')
e('fill-other-value',I,'B',sub(('usize(2)), v)','usize(2)), v / u8(2))')),'body:fill',out='other')
e('fill-other-words',I,'B',sub(('unit { if (usize(2) < len(array_span(k@data)))','unit { if (len(array_span(k@data)) > usize(2))')),'body:fill')
e('note-other',I,'B',sub(('store(k@used, u)','store(k@used, usize(0))')),'body:note')
e('note-two',I,'B',sub(('store(k@used, u)','store(k@used, usize(3)); store(k@used, u)')),'body:note')
e('mark-later-length',I,'B',sub(('let size = len(array_span(k@data)); note(k, usize(1)); size','note(k, usize(1)); len(array_span(k@data))')),'body:mark')
e('grow-forgets-the-old',I,'B',sub((R,'let o = replace(k@data, h); true')),'body:grow','no','-')
e('grow-gives-the-new-back',I,'B',sub((R,'release_heap(h); true')),'body:grow',out='other')
e('grow-twice',I,'B',sub((R,'let o = replace(k@data, h); release_heap(o); release_heap(o); true')),'body:grow','no','-')
e('first-no-guard',I,'B',sub(('if (u < len(s)) { read(element(s, u)) } else { u8(9) }','read(element(s, u))')),'body:first','no','-')
e('first-other-else',I,'B',sub(('{ u8(9) }','{ u8(8) }')),'body:first')
e('done-reads-late',I,'B',sub(('release_heap(b); v }','release_heap(b); let w = loan_read(b) { |r| len(array_span(r)) }; v }')),'body:done','no','-')
e('done-no-release',I,'B',sub(('release_heap(b); v }','v }')),'body:done','no','-')
e('done-other-place',I,'B',sub(('if (usize(2) < len(s)) { read(element(s, usize(2)))','if (usize(1) < len(s)) { read(element(s, usize(1)))')),'body:done')
e('close-other-words',I,'B',sub((L,'{ let Book { data: d, used: u } = k; let v = done(d); v }')),'body:close')
e('close-forgets',I,'B',sub((L,'{ let Book { data, used } = k; u8(0) }')),'body:close','no','-')
e('go-other-used',I,'B',sub(('used: usize(2) }','used: usize(1) }')),'body:go',out='other')
F='loan_write(k) { |w| fill(w, x) };'
e('go-fills-twice',I,'B',sub((F,F+' '+F)),'body:go')
H='Empty => { usize(0) }, Full(h) => {\n'
e('go-forgets-in-an-arm',I,'B',sub((H,H[:-1]+' if (n == usize(77)) { return usize(1); } else { unit };\n')),'body:go','no','-')
e('book-fields-swapped',K,'B',sub(('{ data: HeapArray<u8>, used: usize }','{ used: usize, data: HeapArray<u8> }')),'type:Book')
e('book-one-more',K,'B',sub(('used: usize }','used: usize, more: u8 }'),('used: usize(2) }','used: usize(2), more: u8(0) }'),('{ data, used } = k','{ data, used, more } = k')),'type:Book body:go body:close')
e('got-one-more',K,'B',sub(('Full(HeapArray<u8>), }','Full(HeapArray<u8>), Other, }')),'type:Got','no','-')
e('got-variants-swapped',K,'B',sub(('{ Empty, Full(HeapArray<u8>), }','{ Full(HeapArray<u8>), Empty, }')),'type:Got')
e('make-one-more-parameter',K,'B',lambda t:t.replace('fn make(n: usize)','fn make(n: usize, z: u8)').replace('match make(n)','match make(n, u8(0))'),'sig:make body:make body:grow body:go')
# the tool and its settings; what has nothing to do with it
S=X.BASE['setting']
for u in 'AB':
    e('newer-compiler',G,u,None,'tool',setting=S.replace('0.7.0 sha256 a11a','0.7.2 sha256 b00b')); e('other-c-compiler',G,u,None,'tool',setting=S.replace('gcc 14.2','gcc 15.1'))
    e('nothing',N,u,lambda t:t,''); e('comment-at-top',N,u,lambda t:'// fn cap(n: usize) -> usize { n }\n'+t,''); e('comment-at-end',N,u,lambda t:t+'// the end\n',''); e('each-brace-on-a-line',N,u,lambda t:t.replace(' { ',' {\n'),'')
    e('function-added',N,u,lambda t:t+'fn spare(a: usize) -> usize { a / usize(3) }\n',''); e('type-added',N,u,lambda t:'struct Spare { a: usize, b: u8 }\n'+t,''); e('functions-the-other-way-round',N,u,lambda t:'\n'.join(fs(t)[::-1])+'\n','')
e('contracts-assume',G,'A',None,'mode',setting=S.replace('=check','=assume'))
for f,u in(('cap','A'),('mark','A'),('over','A'),('down','A'),('sensor','A'),('make','B'),('note','B'),('done','B')):
    e('comment-in-'+f,N,u,(lambda f:lambda t:infn(t,f,lambda x:x.replace('{','{ // assert(k < usize(8)); k\n',1)))(f),''); e('renamed-'+f,N,u,(lambda f:lambda t:re.sub(rf'\b{f}\b','other_'+f,t))(f),'',names={f:'other_'+f})
for n,u,a,b in(('field-renamed','A','seen','dirty'),('field-renamed','B','used','place'),('type-renamed','A','Pos','Where'),('type-renamed','B','Book','Shelf'),('variant-renamed','B','Full','Whole')): e(n,N,u,(lambda a,b:lambda t:ren(t,(a,b)))(a,b),'')
for f,u,a,b in(('cap','A','n','m'),('ask','A','k','n'),('keep','A','p','w1'),('first','B','s','t'),('done','B','v','r1'),('grow','B','h','g')): e(f'name-in-{f}',N,u,(lambda f,a,b:lambda t:infn(t,f,lambda x:ren(x,(a,b))))(f,a,b),'')
AS=dict(setting=S.replace('=check','=assume'))
for x in [x for x in X.E if x['unit']=='A' and x['name'] in('ask-tighter','ask-looser','ask-as-choice','over-other-words','go-far-raw','go-far-other','cap-other-in-range','promise-wider','ask-and-cap-exchanged','nothing')]: X.E.append({**x,'name':'assume.'+x['name'],'both':AS})
def check(c):
    c=os.path.abspath(c); D='#include <stdio.h>\n#include "l.h"\nunsigned char c_read(%s k){return k&31;}\nint main(void){for(int x=0;x<256;x+=3)for(int n=0;n<21;n++)printf("%%zu\\n",go((unsigned char)x,(size_t)n));}\n'
    def one(j):
        n,x,b,a=j; ty='unsigned short' if 'k: u16' in a['unit'] else 'unsigned char'
        with tempfile.TemporaryDirectory() as d:
            d=pathlib.Path(d); (d/'a.nl').write_text(a['unit']); (d/'h.h').write_text(f'unsigned char c_read({ty} k);\n')
            p=subprocess.run([c,'--emit-c-library','l','a.nl',*(['--c-header','h.h'] if x['unit']=='A' else [])],cwd=d,capture_output=True,text=True); got='ok' if p.returncode==0 else 'no'; o='-'
            if got=='ok' and x['out']!='-':
                (d/'m.c').write_text(D%ty); q=subprocess.run('cc -O1 -w -I. $(ls *.c) -o m && ./m',shell=True,cwd=d,capture_output=True,text=True); o=hashlib.sha256(q.stdout.encode()).hexdigest() if q.returncode==0 and q.stdout else 'FAILED '+q.stderr[-150:].replace('\n',' ')
            return n,x,got,o,p.stderr[:160].replace('\n',' ')
    Z=[*ThreadPoolExecutor(4).map(one,X.pairs())]; base={r[1]['unit']:r[3] for r in Z if r[1]['name']=='nothing'}; k=0
    for n,x,got,o,t in Z:
        s='-' if x['out']=='-' or got=='no' else 'FAILED' if 'FAILED' in o else 'same' if o==base[x['unit']] else 'other'
        if got!=x['ok'] or s!=x['out']: k+=1; print('NOT AS SAID',n,'said',x['ok'],x['out'],'got',got,s,t,o if 'FAILED' in o else '')
    print('pairs',len(Z),'not as said',k,base)
if __name__=='__main__':
    a=sys.argv[1:]; d=pathlib.Path(X.__file__)
    if a[:1]==['--check']: check(a[1])
    elif a[:1]==['--b']: sys.argv=['changes_b.py',*a[1:]]; exec(compile((d.parent/'changes_b.py').read_text(),'changes_b.py','exec'),{'__name__':'__main__'})
    else: src=d.read_text(); exec(compile(src[src.index("if __name__=='__main__':"):].replace("__name__=='__main__'",'True',1),'changes.py','exec'),X.__dict__)
