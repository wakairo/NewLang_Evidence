import subprocess,sys,re,os,shutil
R='/home/user/NewLang_Compiler/src/'; W='/home/user/w/'
M={
'edge-none':('integer_guard.c','if (outer || !linear_evaluated(l, i, edge))','if (1)'),
'climb-arms':('integer_guard.c','!choice || choice->normal_arms != 1 ||','!choice ||'),
'carried-any':('integer_guard.c','!linear_evaluated(l, index, l->site))','0)'),
'loop-no-path':('integer_guard.c','prior_guard(edge, exit->source_node, body, query);','no_fact; (void)prior_guard;'),
'join-one-edge':('integer_guard.c','for (size_t i = 0; i < 2; ++i) {\n        const NLLinearFact *const other','for (size_t i = 0; i < 2; ++i) {\n        if (!i) { for (const NLLinearFact *f = a; f; f = f->next) both = linear_fact(l, f->form, f->unequal, both); continue; }\n        const NLLinearFact *const other'),
'part-offset':('integer_guard.c','value - package->results[0].value)','value - package->results[0].value == 1 && nl_sem_copied_part(world, package->copied_from, 2) ? 2 : value - package->results[0].value)'),
'variant-any':('integer_guard.c','(fixed && result != (variant ? variant : truth))','(fixed && !variant && result != truth)'),
'payload-first-arm':('integer_guard.c','        joined = possible++ ? join_facts(query, joined, answer) : answer;','        joined = possible++ ? (payload ? joined : join_facts(query, joined, answer)) : answer;'),
'loop-first-break':('integer_guard.c','joined = breaks++ ? join_facts(query, joined, answer) : answer;','joined = breaks++ ? joined : answer;'),
'payload-wrong-value':('integer_guard.c','arm->result_match_payload == atom->value\n','arm->result_match_payload\n'),
'loop-no-count':('integer_guard.c','return breaks == loop->break_edges ? joined : no_fact;','(void)loop; return joined;'),
'variant-stale':('semantic_check.c','branch.artifact->result_match_variant = variants[i];','branch.artifact->result_match_variant = variants[0];'),
'owned-known':('semantic_check.c','!borrowed && binder &&\n            !value.variant) {','!borrowed && binder) {'),
'part-scalar':('integer_guard.c','''                original.scalar_known == current.scalar_known &&
                original.scalar_value == current.scalar_value) {
                value = part;''','''                true) {
                value = part;'''),
}
only=sys.argv[1:]
for n,(f,a,b) in M.items():
    if only and n not in only: continue
    d=W+'mt2/'+n
    if not os.path.exists(d+'/newlangc'):
        s=open(R+f).read(); assert s.count(a)==1,(n,s.count(a))
        try:
            open(R+f,'w').write(s.replace(a,b)); os.makedirs(W+'mt',exist_ok=True)
            if not os.path.isdir(d): shutil.copytree(W+'r2',d); 
            subprocess.run(['bash','-c',f". {W}env.sh; cmake -G Ninja -S /home/user/NewLang_Compiler -B {d}X -DNEWLANG_FRONTEND_ONLY=ON -DBUILD_TESTING=OFF -DCMAKE_BUILD_TYPE=Release -DCMAKE_C_COMPILER=gcc-14 >/dev/null; rm {d}/newlangc; ninja -C {d}X newlangc >/tmp/mt.log && cp {d}X/newlangc {d}/newlangc; rm -rf {d}X"],check=True)
        finally: open(R+f,'w').write(s)
    T='/home/user/NewLang_Compiler/tests/p2493/'
    fails=[x for x in ('relations','arms') if subprocess.run([sys.executable,T+x+'.py',d+'/newlangc','gcc-14','none'],capture_output=True).returncode]
    q=[re.findall(r'wrong ACCEPT (\d+)',subprocess.run([sys.executable,z+'.py',d+'/newlangc','3000','3'],capture_output=True,text=True).stdout) for z in('relfuzz','armfuzz','callfuzz')]
    print(n,'tests that fail:',fails,'random wrong accepts:',q,flush=True)
