"""行8-2の版（f83f846c）の要約の欄を1つずつ壊したコンパイラを作る。python3 fields36.py 元のsrcの木 出力先 [名前…]
元は、本体なしの版なら no-bodies.patch を当てた木。普段の版は MODE=-DNEWLANG_SUMMARY_ENTRIES=needed。どの表が気付くかは README。"""
import subprocess,os,shutil,re,sys
from concurrent.futures import ThreadPoolExecutor
SL='stored_link_internal.h'; 
M={'m1':(SL,'    all.none |= empty;\n','    all.none |= false;\n'),
'm2':(SL,'        all->pointers[all->count++] = (CopyIncoming){c, value};','        { if (all->count < 1) all->pointers[all->count++] = (CopyIncoming){c, value}; }'),
'm3':(SL,'    return e->always && name_present(c, s, values, e->name);','    return true;'),
'm4':(SL,'    return e->always && name_present(c, s, values, e->name);','    return e->always;'),
'm5':('told_call_internal.h','    for (size_t i = 0; ok && i < all->count; ++i)\n        if (all->effects[i].name)\n            ok =','    for (size_t i = 0; ok && i < all->count; ++i)\n        if (all->effects[i].name && (told[i] = told_effect(check, s, values, &(Lent){0}, &all->effects[i], span), true))\n            ok ='),
'm6':(SL,'    if (one && all->count) {','    if (one && all->count && false) {'),
'm7':('entry_premise_internal.h','    if (name)\n        changes_forgotten(c, name, root);','    (void)changes_forgotten;'),
'm8':('effect_log_internal.h','        all->none_absent = all->none ? all->none_absent & more->none_absent\n                                     : more->none_absent;','        all->none_absent |= more->none_absent;'),
'm9':(SL,'    all->none |= !nl_sem_absent_variant(link, none);' if False else '        all->none |= !nl_sem_absent_variant(link, none);','        (void)none;'),
'm10':('function_summary_internal.h','            if (k >= s->written_count || !end_writes(s, end, k + 1))','            if (k >= s->written_count || (i && !end_writes(s, end, k + 1)))'),
'm11':(SL,'    bounds[some - 1] = payload;\n        nl_sem_end_value(c, payload);' if False else '        nl_sem_end_value(c, payload);','        ;')}
FS='function_summary_internal.h'; EL='effect_log_internal.h'
M.update({
'n1':('semantic_check.c','    forget_met_roots(check->context, places);','    (void)forget_met_roots;'),
'n2':(FS,'    const WrittenEnd end = {c->written, c->absent};\n    for','    const WrittenEnd end = {c->written, c->absent};\n    if (s && s->end_count) return;\n    for'),
'n4':(SL,'                  .other = stored->other || !mine};','                  .other = !mine};'),
'n5':(SL,'    if (stored->other ||\n','    if (\n'),
'n6':(FS,'        all.absent &= end.absent;','        all.absent = i ? all.absent | end.absent : end.absent;'),
'n7':(FS,'    c->written = written | (told','    c->written |= written | (told'),
'n8':('semantic_check.c','    check->context->written = written;\n    check->context->absent = absent;\n    return id;','    return id;'),
'n10':(SL,'            return false;\n    return true;\n}\n\n/* Whether the callee can have stored','            return true;\n    return true;\n}\n\n/* Whether the callee can have stored'),
'n12':(SL,'            always ? number.scalar_bounds','            true ? number.scalar_bounds'),
'n13':(SL,'        (!always && !link_choice(','        (false && !link_choice('),
'n14':(EL,'    all->values |= more->values;','    all->values = more->values;'),
'n15':(EL,'    all->none |= more->none;','    all->none = more->none;'),
'n16':(EL,'    all->other |= more->other;','    (void)0;'),
'n17':(EL,'    all->some |= more->some;','    all->some = more->some;'),
'n18':(SL,'    if (link->unknown','    if (link->unknown')})
M.pop('n18')
S,B=sys.argv[1],sys.argv[2]+'/'; os.makedirs(B,exist_ok=True)
def go(k):
    f,a,b=M[k]; d=B+k; shutil.copytree(S,d+'-s',dirs_exist_ok=True); p=f'{d}-s/src/{f}'; s=open(p).read()
    if s.count(a)!=1: return k,'置換できない',s.count(a)
    open(p,'w').write(s.replace(a,b))
    subprocess.run(['cmake','-G','Ninja','-S',d+'-s','-B',d,'-DCMAKE_C_COMPILER=gcc-14','-DNEWLANG_FRONTEND_ONLY=ON','-DBUILD_TESTING=OFF','-DCMAKE_BUILD_TYPE=Release','-DCMAKE_C_FLAGS_RELEASE=-O1',*(os.environ.get('MODE') or '-DNEWLANG_SUMMARY_RETURN=never -DNEWLANG_SUMMARY_ENTRIES=always').split()],capture_output=True)
    q=open(d+'/build.ninja').read().replace('-Werror',''); open(d+'/build.ninja','w').write(q); r=subprocess.run(['ninja','-j2','-C',d,'newlangc'],capture_output=True,text=True)
    x=(k,r.returncode,r.stdout[-300:] if r.returncode else ''); subprocess.run(['cp',d+'/newlangc',B+k+'.bin']) if not r.returncode else 0; shutil.rmtree(d+'-s'); shutil.rmtree(d); return x
M['base']=(SL,'#ifndef NEWLANG_STORED_LINK_INTERNAL_H','#ifndef NEWLANG_STORED_LINK_INTERNAL_H ')
if __name__=='__main__':
    with ThreadPoolExecutor(3) as e:
        for x in e.map(go,sys.argv[3:] or M): print(x,flush=True)
