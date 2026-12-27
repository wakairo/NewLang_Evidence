import subprocess,shutil,sys
C='src/control.c';S='src/semantic_check.c'
M={
'slot':(C,"            if (h->slots[i] != ids[i] || ids[i] > o->values ||\n                !same_owner(a, b, ids[i], 0))","            if (ids[i] > b->value_count ||\n                !same_owner(a, a, h->slots[i], 0))"),
'same':(C,"ids[i] > o->values ||\n                !same_owner(a, b, ids[i], 0))","ids[i] > o->values)"),
'both':(C,"            if (h->slots[i] != ids[i] || ids[i] > o->values ||\n                !same_owner(a, b, ids[i], 0))","            if (0)"),
'none':(S,"        bool ended = nl_control_exits_count(exits) != 0;","        bool ended = true;"),
'edge':(S,"            ended = b && (j >= b->domain_count || !b->domains[j].live);","            ended = b != NULL;"),
'place':(S,"                !c->places[i].live || c->places[i].governing_domain != j + 1;","                true;"),
}
for n,(f,a,b) in M.items():
    s=open(f).read();assert s.count(a)==1,n
    open(f,'w').write(s.replace(a,b))
    r=subprocess.run(['ninja','-C','/tmp/m/upb','newlangc'],capture_output=True,text=True)
    if r.returncode: 
        # an unused helper stops the build; keep it referenced
        open(f,'w').write(s.replace(a,b).replace("static bool same_owner(","__attribute__((unused)) static bool same_owner("))
        r=subprocess.run(['ninja','-C','/tmp/m/upb','newlangc'],capture_output=True,text=True)
    print(n,r.returncode, r.stdout[-300:] if r.returncode else '');shutil.copy('/tmp/m/upb/newlangc','/tmp/m/mut_'+n)
    open(f,'w').write(s)
