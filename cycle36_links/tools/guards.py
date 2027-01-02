import subprocess,sys,os,shutil,importlib.util,time
from concurrent.futures import ThreadPoolExecutor
ROOT={'b':'/home/user/w/wt_s3','nb':'/home/user/w/wt_nb'}; T='/tmp/v36/mu'
D='-DNL_REUSE_ANSWERS=1 -DNL_SUMMARY_ENTRIES=ENTRIES_NEEDED -DNL_SUMMARY_RETURN=RETURN_NEEDED'.split()
def cc(src,c,o):
  nb='/nb/' in o or 'nb/sc.o' in o or 'wt_nb' in src
  return subprocess.run(['gcc-14','-O1','-w','-std=c17','-D_GNU_SOURCE',*([x.replace('ENTRIES_NEEDED','ENTRIES_ALWAYS').replace('RETURN_NEEDED','RETURN_NEVER') for x in D] if nb else D),'-I'+src,'-I'+ROOT['b']+'/include','-c',src+'/'+c,'-o',o],capture_output=True,text=True)
def base():
    J=[]
    for k,r in ROOT.items():
        os.makedirs(f'{T}/{k}',exist_ok=True)
        J+=[(r+'/src',c,f'{T}/{k}/{c}.o') for c in os.listdir(r+'/src') if c.endswith('.c') and c!='semantic_check.c']
    with ThreadPoolExecutor(4) as e:
        for x in e.map(lambda a:cc(*a),J): assert not x.returncode,x.stderr[:300]
F,C,E,U,S,L,P,W='function_summary_internal.h','carried_premise_internal.h','entry_premise_internal.h','call_premise_internal.h','semantic_check.c','stored_link_internal.h','told_call_internal.h','weakened_entry_internal.h'
M=[
('copy: rights ignored',E,'now.readable == given.readable &&\n                   now.writable == given.writable &&','true &&'),
('copy: scope and assumed ignored',E,'now.scope == given.scope && now.assumed == given.assumed &&','true &&'),
('copy: target ignored',E,'now.place == given.place && now.incarnation == given.incarnation &&','true &&'),
('copy: count ignored',E,'given.writable && !v->reference_count','given.writable'),
('copy: type ignored',E,'name > 64 || s->names[name - 1].type != v->type)','name > 64)'),
('absent for any variant',E,'        variant == none)\n','        variant)\n'),
('changes are not forgotten',E,'        changes_forgotten(c, name, root);','        (void)changes_forgotten;'),
('forgotten: entry name kept',E,'    v->entry_name = 0;\n',''),
('forgotten: copies kept',E,'    v->scalar_bounds.from = 0;\n    if','    if'),
('forgotten: link name kept',E,'    if (!v->reference.place)\n        v->reference.named = 0;\n',''),
('carried name of a changed target',U,'             !(n.how == NAMED_TARGET && name_changed(c, whole.name)))','             (name_changed(c, whole.name) || true))'),
('variant unknown is present',U,'(!id || c->values[id - 1].variant != n.step + 1)','id && c->values[id - 1].variant && c->values[id - 1].variant != n.step + 1'),
('carried whole always',U,'        if (!part || !whole || mine','        if (false && mine'),
('write to one of two',U,'    if (p->write || p->ends)\n        return "the pointer can lead','    if (false)\n        return "the pointer can lead'),
('only the first choice is asked',U,'!why && i < v.reference_count','!why && i < 1'),
('meets: only the first',U,'    for (size_t i = 0; v && i < nl_sem_ref_count(*v); ++i) {','    for (size_t i = 0; v && i < 1; ++i) {'),
('meets: other first',U,'        for (size_t i = 0; other && i < nl_sem_ref_count(c->values[other - 1]);','        for (size_t i = 0; other && i < 1;'),
('no existing root: named_value',U,'const NLReferenceFacts ref = pointer_target(c, id, 0);\n    if (!ref.place)\n        return 0;','const NLReferenceFacts ref = c->values[id-1].reference;\n    if (!ref.place)\n        return 0;'),
('no existing root: premise',U,'return target_broken(c, p, pointer_target(c, pointer, 0),','return target_broken(c, p, v.reference,'),
('no existing root: followed',C,'!pointer_target(c, pointer, domain).place','!v.reference.place'),
('no existing root: carry',C,'? pointer_target(c, pointer.value, 0)','? c->values[pointer.value - 1].reference'),
('no existing root: ref_from_ptr',S,'NLPlaceId target = named_link_root(c, pv, domain);','NLPlaceId target = 0; (void)named_link_root;'),
('target: not live',F,'p->named == name && p->live &&','p->named == name &&'),
('target: any Domain',F,'(!domain || p->governing_domain == domain)','(domain || true)'),
('alone: overlap ignored',L,'        !effect_alone(&s->effects, e) ||','        (false && !effect_alone(&s->effects, e)) ||'),
('the value before is dropped',L,'        (!always &&\n         !link_choice','        (false &&\n         !link_choice'),
('always without the variant',L,'return e->always && name_present(c, s, values, e->name);','return e->always;'),
('always of every effect',F,'        e->always = e->slot && s->end_count && !s->ends_open;\n','        e->always = e->slot; continue;\n'),
('always: open ends',F,'e->slot && s->end_count && !s->ends_open','e->slot && s->end_count'),
('always: first end only',F,'e->always && k < s->end_count; ++k)','e->always && k < 1; ++k)'),
('written in a loop',S,'    check->context->written = written;\n    check->context->absent = absent;\n    return id;','    (void)written;(void)absent;\n    return id;'),
('written of a body',F,'    c->written = written | (told ? log->told_written : 0);\n    c->absent = absent;','    (void)told;(void)written;(void)absent;'),
('join: any way',F,'                all.written &= ~(UINT64_C(1) << k);','                (void)0;'),
('join: absent of any',F,'        all.absent &= end.absent;','        all.absent = i ? all.absent | end.absent : end.absent;'),
('None is not told',L,'    if (known && stored->none) {','    if (false) {'),
('other is ignored',L,'    if (stored->other ||\n','    if ((stored->other && !stored->values && !stored->some && !stored->none) ||\n'),
('stored: other not added',"effect_log_internal.h",'    all->other |= more->other;\n',''),
('number: before is dropped',L,'                effect_always(c, s, values, e)\n                    ? after.scalar_bounds','                (e || effect_always(c, s, values, e))\n                    ? after.scalar_bounds'),
('number: range of the callee ignored',L,'    out->scalar_bounds.upper = range.upper;','    out->scalar_bounds.upper = all ? given.upper : range.upper;'),
('number: one origin',L,'        given = any ? nl_integer_range_hull(given, one.range) : one.range;','        given = one.range;'),
('carried: number of the callee',L,'            known.from = number.scalar_bounds.from;','            known.from = stored->from;'),
('told: effect is a Copy for all',P,'    if (effect->kind == EFFECT_CHANGE && !at->span && premises_of(c) &&','    if (!at->span && premises_of(c) &&'),
('one by one',P,'''        ok = host(check,
                  nl_fixed_change(check->context, links[i].place,''','''        if (i) continue;
        ok = host(check,
                  nl_fixed_change(check->context, links[i].place,'''),
('weakened: stored not compared',W,'                same_stored(told, s, &a->effects[i].stored,\n                            &b->effects[j].stored);','                (same_stored(told, s, &a->effects[i].stored,\n                            &b->effects[j].stored) || true);'),
('weakened: always not compared',W,'                a->effects[i].always == b->effects[j].always &&\n',''),
('P02: ended variable',S,'(root.live && root.implicit_local)','root.implicit_local'),
('P02: any root',S,'(root.live && root.implicit_local)','root.live'),
('slot of parts',F,'                .slot = lent->places[i].path.depth || lent->places[i].span\n                            ? 0\n                            : written_slot(s, e->name, &e->path)};','                .slot = written_slot(s, e->name, &e->path)};'),
('began is not set',F,'draft->since = c->summaries->log.began = c->summaries->log.clock;','draft->since = c->summaries->log.clock;'),
('log keeps old stored',"effect_log_internal.h",'    if (e->last <= log->began)\n        e->stored = (Stored){0};\n',''),
('rights and target ignored',E,'''    return now.place == given.place && now.incarnation == given.incarnation &&
                   now.scope == given.scope && now.assumed == given.assumed &&
                   now.provenance == given.provenance &&
                   now.readable == given.readable &&
                   now.writable == given.writable && !v->reference_count''','    (void)given; (void)now;\n    return true'),
]

M=[m for m in M if m[0] not in('no existing root: named_value','the value before is dropped','None is not told','number: before is dropped','told: effect is a Copy for all','one by one')]+[
('no existing root: named_value',U,'const NLReferenceFacts ref = pointer_target(c, id, 0);\n    if (!ref.place || ref.assumed)','const NLReferenceFacts ref = c->values[id-1].reference;\n    if (!ref.place || ref.assumed)'),
('named_value: assumed',U,'pointer_target(c, id, 0);\n    if (!ref.place || ref.assumed)','pointer_target(c, id, 0);\n    if (!ref.place)'),
('the value before is dropped',L,'        (!always && !link_choice','        (false && !link_choice'),
('None is not told',L,'    all.none |= empty;\n',''),
('None of a link is not told',L,'        all->none |= !nl_sem_absent_variant(link, none);\n','        (void)none;\n'),
('an unknown pointer is forgotten',L,'    else\n        all->unknown = true;','    else\n        (void)0;'),
('more than one is as one',L,'all->values == 1 && !all->none;','!all->none;'),
('number: before is dropped',L,'            always ? number.scalar_bounds','            (before.type || always) ? number.scalar_bounds'),
('told: stored of an exchange',P,'    if (mine && !told.absent && effect->kind == EFFECT_CHANGE)','    if (mine && !told.absent)'),
('one by one',P,'        if (all->effects[i].name)\n','        if (all->effects[i].name &&\n            (told[i] = told_effect(check, s, values, &(Lent){0}, &all->effects[i], span), true))\n'),
('the link may not be changed',P,'        ok = element_change_allowed(check, field, at->value, span);','        ok = true;'),
('the roots of a body stay met',S,'        c->places[i].met = false;','        (void)c;'),
('a name is enough to find a root',F,'if (p->met && p->named','if (p->named'),
('the change of a link is not noted',P,'            note_effect(check, field, EFFECT_CHANGE);\n',''),
]
if os.environ.get('PAIR'): M=[('none: always pruned',L,'               c->values[id - 1].variant != some;','               false;'),('none: join of states',"effect_log_internal.h",'all->none ? all->none_absent & more->none_absent','all->none ? all->none_absent | more->none_absent'),('none: never pruned',L,'    bool none = stored->none, gone = false;','    bool none = stored->none, gone = false; return none;'),('both meet',C,'if (!why && premise_meets(','if (false && premise_meets('),('both domains',C,'if (!why && domains_meet(','if (false && domains_meet('),('no root effect name',P,'effect_note_path(&c->summaries->log, 0, name, &effect->path, effect->kind,\n                     &stored);','(void)effect_note_path;'),('refresh 1',P,'    if (ok)\n        refresh_sum_bindings(check, at->place);','')]
if os.environ.get('OLD'):
    ns={}; exec(open('/tmp/v36/m3list.py').read(),ns); M=ns['M']
EV=r'''
import sys,subprocess,collections,os,re
b,nb=sys.argv[1:3]; seed=int(sys.argv[3])
sys.argv=['x','gcc-14','none',b]; sys.path[:0]=['/home/user/w/wt_s3/tests/p2596','/tmp/v36','/tmp/f36/f2665']
import links,shown
sys.modules.pop('ways',None); sys.path.insert(0,'/home/user/w/d18/ev/cycle36_links')
import ways
wm=ways.make
class WW: make=staticmethod(wm)
import again
from concurrent.futures import ThreadPoolExecutor
def r(k,t):
    q=subprocess.run([k,'--check','/dev/stdin'],input=t,capture_output=True,text=True,timeout=100); return q.returncode
ex=ThreadPoolExecutor(1); out=[]
for n,m in(('links',links),('shown',shown)):
    a=sum(r(b,t)!=0 for t in m.ACCEPTED.values()); f=[x for x,(t,k) in m.REFUSED.items() if r(b,t)==0]
    an=sum(r(nb,t)!=0 for t in m.ACCEPTED.values()); fn=sum(r(nb,t)==0 for t,k in m.REFUSED.values())
    out.append(f'{n} lost {a} false {len(f)} bare lost {an} false {fn}'+(' e.g. '+f[0] if f else ''))
os.environ['ONE']='1'
for n,m in(('again',again),('ways',WW)):
    z=[r(nb,m.make(s))*10+r(b,m.make(s)) for s in range(seed,seed+300)]; out.append((n,z))
import pickle; pickle.dump(out,open(b+'.pkl','wb'))
'''
open(T+'/ev.py','w').write(EV)
def build(i,f,a,b):
    o={}
    for k,r in ROOT.items():
        d=f'{T}/m{i}{k}'; shutil.rmtree(d,ignore_errors=True); shutil.copytree(r+'/src',d); p=d+'/'+(f or S); s=open(p).read()
        if f:
            if s.count(a)!=1 and not a.startswith('if (!why && '): shutil.rmtree(d); return f'!! count {s.count(a)}'
            open(p,'w').write(s.replace(a,b))
        x=cc(d,S,d+'/sc.o')
        if x.returncode: return '!! '+[l for l in x.stderr.split('\n') if 'error' in l][0][:200]
        q=subprocess.run(f'gcc-14 -o {T}/x{i}{k} {d}/sc.o {T}/{k}/*.o -lm',shell=True,capture_output=True,text=True)
        if q.returncode: return '!! link '+q.stderr[:200]
        shutil.rmtree(d)
    q=subprocess.run(['python3','-B',T+'/ev.py',f'{T}/x{i}b',f'{T}/x{i}nb','7000000'],capture_output=True,text=True)
    if q.returncode: return '!! ev '+q.stderr[-300:]
    import pickle; return pickle.load(open(f'{T}/x{i}b.pkl','rb'))
if __name__=='__main__':
    if sys.argv[1:]==['base']: base(); import pickle; z=build('B',None,'',''); print(z[:2],[sum(v%10==0 for v in x[1]) for x in z[2:]],[sum(v<10 for v in x[1]) for x in z[2:]]); pickle.dump(z,open(T+'/base.pkl','wb')); sys.exit()
    import pickle; B=pickle.load(open(T+'/base.pkl','rb'))
    want=sys.argv[1:]; sel=[(i,m) for i,m in enumerate(M) if not want or any(w in m[0] for w in want) or str(i) in want]
    def one(x):
        i,(n,f,a,b)=x; z=build(i,f,a,b)
        if isinstance(z,str): return n,z
        t=[y for y in z[:2]]; g=[]
        for (k,v),(_,w) in zip(z[2:],B[2:]):
            g.append(f'{k}: false {sum(p%10==0!=q%10 for p,q in zip(v,w))} lost {sum(p%10!=0==q%10 for p,q in zip(v,w))} bare false {sum(p<10<=q for p,q in zip(v,w))} lost {sum(q<10<=p for p,q in zip(v,w))}')
        ch=[y for y,y0 in zip(t,B[:2]) if y!=y0]
        return n,' | '.join(ch or ['TESTS SAME'])+' || '+' ; '.join(g)
    with ThreadPoolExecutor(4) as e:
        for i,(n,z) in enumerate(e.map(one,sel)): print('##',sel[i][0],n,'=>',z,flush=True)
