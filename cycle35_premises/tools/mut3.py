import subprocess,sys,re,os
W='/home/user/w/wt_mut/src/'; B='/home/user/w/d18/mut'
M=[
('roots_followed off','carried_premise_internal.h','    const bool followed =\n        why || !mine || roots_followed(check, s, call.values, span);','    const bool followed = true; (void)roots_followed;'),
('premises_proved off','semantic_check.c','    if (!s || !s->shown)\n        return;\n','    if (!s || s->shown || !s->shown)\n        return;\n'),
('carry meet off','carried_premise_internal.h','        if (!why && premise_meets(c, s, call->values, p))','        if (false && premise_meets(c, s, call->values, p))'),
('show meet off','carried_premise_internal.h','        if (!why && premise_meets(c, s, call->values, &s->premises[i]))','        if (false && premise_meets(c, s, call->values, &s->premises[i]))'),
('carried_meet off','carried_premise_internal.h','    if (!why && door(DOOR_CARRY_MEET) && carried_meet(c, mine, s, call))','    if (false && carried_meet(c, mine, s, call))'),
('carry domains off','carried_premise_internal.h','    if (!why && domains_meet(c, s, call->values, &a, &b))\n        why = "two names are one Domain";\n    if (!why && s->unused)','    if (false && domains_meet(c, s, call->values, &a, &b))\n        why = "two names are one Domain";\n    if (!why && s->unused)'),
('show domains off','carried_premise_internal.h','    if (!why && domains_meet(c, s, call->values, &a, &b))\n        why = "two names are one Domain";\n    return why','    if (false && domains_meet(c, s, call->values, &a, &b))\n        why = "two names are one Domain";\n    return why'),
('carry arguments off','carried_premise_internal.h','    if (!why && s->unused)\n        why = arguments_broken(check, f, s, call, span);','    if (!why && s->unused)\n        why = NULL;'),
('show arguments off','carried_premise_internal.h','    return why ? why : arguments_broken(check, f, s, call, span);','    (void)arguments_broken; (void)span; (void)f;\n    return why;'),
('broken off','carried_premise_internal.h','        why = premise_broken(c, s, call->values, &s->premises[i], &open);','        why = NULL; open = false; (void)open;'),
('root effect off','told_call_internal.h','    if (name_absent(c, s, values, effect->name))\n        return true;','    if (name_absent(c, s, values, effect->name) || effect->name)\n        return true;'),
('root effect not handed on','told_call_internal.h','    effect_note_path(&c->summaries->log, 0, name, &effect->path, effect->kind);','    (void)effect_note_path;'),
('refresh off','told_call_internal.h','        refresh_sum_bindings(check, at.place);\n        return true;','        return true;'),
('ends allowed','entry_premise_internal.h','!p->a || !p->b || p->ends','!p->a || !p->b'),
('kinds allowed','entry_premise_internal.h','(p->kind != PREMISE_LIVE || !p->a || !p->b || p->ends)','false'),
('effect needs no write premise','entry_premise_internal.h','        bool known = !e->name;','        bool known = true;'),
('effect kinds allowed','entry_premise_internal.h','if (e->kind != EFFECT_CHANGE || !known)','if (!known)'),
('result type any','entry_premise_internal.h','        f->body->foreign || !summarized_value_type(c, f->result))','        f->body->foreign || (false && !summarized_value_type(c, f->result)))'),
('more ignored','entry_premise_internal.h','!s->walked || s->more || s->effects.unknown','!s->walked || s->effects.unknown'),
('unknown effects allowed','entry_premise_internal.h','s->more || s->effects.unknown ||','s->more ||'),
('effect names one','effect_log_internal.h','e->name != name || ',''),
('weak name','function_summary_internal.h','set->effects[i].name == effect->name &&',''),
('lends ignored','function_summary_internal.h','if (!found && !lends && e->name)','if (!found && e->name)'),
('lent effect of names twice','function_summary_internal.h','bool found = e->root > places && !e->name','bool found = e->root > places'),
]
only=sys.argv[1:]
M+=[('export too','entry_premise_internal.h','    if (!follows)\n        return false;','    if (!follows && !f)\n        return false;'),('renamed ignored','same_continuation.c','*renamed |= *same && p.renamed;','*renamed |= false;')]
M.append(('both arguments off','call_premise_internal.h','    c->summaries->failed |= probe.status == NL_CHECK_OUT_OF_MEMORY;\n    return why;','    c->summaries->failed |= probe.status == NL_CHECK_OUT_OF_MEMORY;\n    return why ? NULL : NULL;'))
M.append(('three belts off','entry_premise_internal.h','!s->walked || s->more || s->effects.unknown ||','!s->walked ||'))
def changed(A,B,sets):
    r=subprocess.run(['python3','/tmp/lost.py',A,B]+sets,capture_output=True,text=True); return ' | '.join(l[:170] for l in r.stdout.split('\n') if l and 'same' not in l and 'by summ' not in l) or 'no change'
for n,f,a,b in M:
    if only and n not in only: continue
    s=open(W+f).read()
    if s.count(a)!=1: print(n,'!! count',s.count(a)); continue
    open(W+f,'w').write(s.replace(a,b))
    try:
        q=subprocess.run(['ninja','newlangc','newlangc_first_always'],cwd=B,capture_output=True,text=True)
        if q.returncode: print(n,'!! build',[l for l in q.stdout.split('\n') if 'error' in l][:2]); continue
        t=subprocess.run(['python3','-B','/home/user/w/wt_s3/tests/p2596/shown.py','gcc-14','none',B+'/newlangc',B+'/newlangc_first_always'],capture_output=True,text=True)
        p=subprocess.run(['python3','-B','/home/user/w/wt_s3/tests/p2596/premises.py',B+'/newlangc'],capture_output=True,text=True)
        e=lambda r: 'ok' if not r.returncode else 'FOUND '+r.stderr.strip().split('\n')[-1][:90]
        print('##',n,'| shown',e(t),'| premises',e(p),'| sets',changed('/tmp/s3ja',B+'/newlangc_first_always',['nest:100000:3000','rec:100000:1000','premise','rights','neg','py:hand35']),flush=True)
    finally: open(W+f,'w').write(s)
