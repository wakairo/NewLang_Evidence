import re,subprocess,os,sys
W='/home/user/w'; src='/home/user/NewLang_Compiler/src/same_continuation.c'; s=open(src).read()
muts={
 'none':'static bool same_id(', 'span':'a->span_start != b->span_start || a->span_length != b->span_length ||',
 'variant':'|| a->variant != b->variant','scalar':'!same_scalar(a, b) ||','absent':'a->absent_variants != b->absent_variants',
 'content-place':'!same_content(p, a->current_value, b->current_value) ||',
 'place-incarnation':'a->incarnation != b->incarnation ||\n        !same_content',
 'known':'known_value(p->a, &p->a->values[a - 1]) &&\n           known_value(p->b, &p->b->values[b - 1]) && ',
 'refset':'if (!same_reference(p, a->references[i], b->references[i]))',
 'result':'if (!same_value(p, left, right))',
 'places':'if (!same_place(p, i + 1))','entryvalue':'if (!same_entry_value(p, i + 1))','binding':'if (!same_binding(p, &a->bindings[i], &b->bindings[i]))',
 'newer':'return newer_ended(entry, a, p->values[0], p->payloads[0]) &&\n           newer_ended(entry, b, p->values[1], p->payloads[1]);',
 'payload-unobserved':'unobserved(p->a, x->payload_place, true) &&\n           unobserved(p->b, y->payload_place, true)',
}
rep={'none':'static bool same_id(','absent':'0','known':'','refset':'if (0)','result':'if (0)','places':'if (same_place(p, i + 1), 0)','entryvalue':'if (same_entry_value(p, i + 1), 0)','binding':'if (0)','newer':'return true;','payload-unobserved':'true','place-incarnation':'!same_content','content-place':'(same_content(p, a->current_value, b->current_value), 0) ||'}
for n,o in muts.items():
    if n in ('content-place','places'): continue
    if s.count(o)!=1: print(n,'COUNT',s.count(o)); continue
    open(f'{W}/v-mut/src/same_continuation.c','w').write(s.replace(o,rep.get(n,'')))
    b=subprocess.run(['ninja','-C',f'{W}/l/mut','newlangc'],capture_output=True,text=True)
    if b.returncode: print(n,'BUILD',b.stdout[-300:]); continue
    out=[]
    for part in ('repeated','left'):
        r=subprocess.run(['python3','tests/p2493/run.py',part,f'{W}/l/mut/newlangc','gcc-14','none'],capture_output=True,text=True,cwd='/home/user/NewLang_Compiler')
        out.append('ok' if r.returncode==0 else 'CAUGHT '+(re.findall(r'p2493-\w+/([\w-]+)',r.stderr) or ['?'])[-1])
    r=subprocess.run(['python3',f'{W}/gen/close93.py',f'{W}/l/mut/newlangc','150','1'],capture_output=True,text=True); out.append('fuzz %d'%r.stdout.count('BAD'))
    print(n,out,flush=True)
