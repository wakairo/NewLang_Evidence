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
'contradiction-proves':[('!nl_linear_agreed(facts, &goal, linear_maximum, l->atoms);','!nl_linear_proves(facts, &goal, linear_maximum, l->atoms);')],
'no-agreed':[(' &&\n            !nl_linear_agreed(facts, &goal, linear_maximum, l->atoms);',';')],
'stale-call':[('SC','        function = c->functions[function_id - 1];\n        if (check->term','        if (check->term')],
}
def put(p,t):
    if open(p).read()!=t: open(p,'w').write(t)
def build(n):
    s,c,cc=O,OC,OCC
    for m in M[n]:
        if m[0]=='SC': assert c.count(m[1])==1; c=c.replace(m[1],m[2])
        elif m[0]=='CC': assert cc.count(m[1])==1; cc=cc.replace(m[1],m[2])
        else: assert s.count(m[0])==1,(n,s.count(m[0]),m[0]); s=s.replace(*m)
    put(S,s);put(SC,c);put(CC,cc)
    b='/home/user/w/mut/b'
    if not os.path.isdir(b): subprocess.run(['cmake','-G','Ninja','-S','/home/user/w/mut/src','-B',b,'-DNEWLANG_FRONTEND_ONLY=ON','-DBUILD_TESTING=OFF','-DCMAKE_BUILD_TYPE=Release','-DCMAKE_C_COMPILER=gcc-14','-DCMAKE_C_FLAGS=-Wno-error'],check=True,capture_output=True)
    r=subprocess.run(['ninja','-C',b,'newlangc'],capture_output=True,text=True)
    assert r.returncode==0,(n,r.stdout[-1500:])
    os.makedirs('/home/user/w/mut/bin',exist_ok=True); shutil.copy(b+'/newlangc',f'/home/user/w/mut/bin/{n}')
if __name__=='__main__':
    for n in M: build(n)
