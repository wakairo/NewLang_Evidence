import subprocess,sys,shutil,os,re
S='/home/user/w/mut/src/src/integer_guard.c'; O=open('/home/user/NewLang_Compiler/src/integer_guard.c').read()
SC='/home/user/w/mut/src/src/semantic_check.c'; OC=open('/home/user/NewLang_Compiler/src/semantic_check.c').read()
CC='/home/user/w/mut/src/src/control.c'; OCC=open('/home/user/NewLang_Compiler/src/control.c').read()
E1='''        if (!entry_keeps(body, relation, path, &kept) ||'''
KE='''    if (!entry_keeps(body, relation, path, kept))
        return false;'''
CL='''        if (kept)
            continue;
        if (refused)'''
RP='''    const NLCheckStatus relations = nl_loop_relations_replay(loop->body);'''
EX='''            (kept &&
             !exits_keep(body, relation,'''
LC='''    if (!loop->closed)
        return true;
'''
DROP='''        if (kept)
            continue;
        if (refused) {
            memmove(&loop->kept[i], &loop->kept[i + 1], (loop->count - i - 1) * sizeof(loop->kept[0]));
            --loop->count; i = %s;
            continue;
        }
        if (refused)'''
M={
'none':[],
'close-unproved':[(CL,CL.replace('if (kept)','if (kept || refused)'))],
'nothing-proved':[(CL,CL.replace('if (kept)','if (kept || refused || !refused)'))],
'no-entry':[(E1,'        kept = true;\n        if (false ||'),(KE,'    (void)entry_keeps; *kept = true;')],
'no-entry-check-only':[(E1,'        kept = true;\n        if ((!refused && !entry_keeps(body, relation, path, &kept)) ||'),(KE,'    (void)entry_keeps; *kept = true;')],
'entry-assumes':[('    body->loop_relations->count = 0;\n','')],
'no-break':[('? exits_keep(body, &relation, NL_EXIT_BREAK, path, &kept)','? (kept = true)')],
'no-continue':[(EX,EX.replace('(kept &&','(kept && false &&')),(LC,'    return true;\n')],
'no-late-continue':[(LC,'    return true;\n')],
'one-falls-alone':[(CL,DROP%'i - 1')],
'one-falls-alone-recheck-rest':[(CL,DROP%'(size_t)-1')],
'any-atom':[('        if (!own && !before_loop(body, atom))\n            return false;\n','        (void)before_loop;\n')],
'guards-after':[('    if (l->before && !guard_precedes(l->before, g))\n        return true;\n','    (void)guard_precedes;\n')],
'guard-whole-only':[('    return condition && condition->span.end_byte <= loop->start;','    (void)condition; return false;')],
'guard-ignores-condition':[('    return condition && condition->span.end_byte <= loop->start;','    return condition && n->span.start_byte <= loop->start;')],
'contradiction-proves':[('            linear_contradicts(l, facts) && !linear_agreed(l, facts, &goal);','            false && linear_agreed(l, facts, &goal);')],
'no-refusals':[('LOOP_REFUSALS = 8 ','LOOP_REFUSALS = 0 ')],
'two-refusals':[('LOOP_REFUSALS = 8 ','LOOP_REFUSALS = 2 ')],
'no-replay':[('CC',RP,'    const NLCheckStatus relations = NL_CHECK_OK;')],
'forget-refused':[('        lists_relation(loop->refused, relation))','        false)')],
}
def put(p,t):
    if open(p).read()!=t: open(p,'w').write(t)
def build(n):
    s,c,cc=O,OC,OCC
    for m in M[n]:
        if m[0]=='CC': assert cc.count(m[1])==1; cc=cc.replace(m[1],m[2])
        else: assert s.count(m[0])==1,(n,s.count(m[0]),m[0]); s=s.replace(*m)
    put(S,s);put(SC,c);put(CC,cc)
    b='/home/user/w/mut/b'
    if not os.path.isdir(b): subprocess.run(['cmake','-G','Ninja','-S','/home/user/w/mut/src','-B',b,'-DNEWLANG_FRONTEND_ONLY=ON','-DBUILD_TESTING=OFF','-DCMAKE_BUILD_TYPE=Release','-DCMAKE_C_COMPILER=gcc-14','-DCMAKE_C_FLAGS=-Wno-error'],check=True,capture_output=True)
    r=subprocess.run(['ninja','-C',b,'newlangc'],capture_output=True,text=True)
    assert r.returncode==0,(n,r.stdout[-1500:])
    os.makedirs('/home/user/w/mut/bin',exist_ok=True); shutil.copy(b+'/newlangc',f'/home/user/w/mut/bin/{n}')
if __name__=='__main__':
    T='/home/user/NewLang_Compiler/tests/p2506/loops.py'
    for n in (sys.argv[1:] or M):
        build(n)
        r=subprocess.run([sys.executable,'/tmp/lt.py',f'/home/user/w/mut/bin/{n}'],capture_output=True,text=True)
        l=[x.split()[0] for x in r.stdout.splitlines() if ' want ' in x]
        print(n,len(l),l[:6],r.stderr[-200:],flush=True)
