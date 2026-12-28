import sys,os,subprocess,json,shutil,collections
from concurrent.futures import ThreadPoolExecutor
S='/home/user/w/wt_c19/';B='/home/user/w/d18/s96/';M='/tmp/mut/'
C='semantic_check.c';H='function_summary_internal.h'
def sub(a,b,f=C): return [(f,a,b)]
m={
'元のまま':[],
'store と replace を記録しない':sub("            note_effect(check, place,\n                        heap_exchange ? EFFECT_EXCHANGE : EFFECT_CHANGE);\n",""),
'swap の2つ目を記録しない（store だけ落とす）':sub("            note_effect(check, place,\n                        heap_exchange","            if (kind != NL_CHECKED_STORE) note_effect(check, place,\n                        heap_exchange"),
'配列の入替えを、ただの変更とする':sub("heap_exchange ? EFFECT_EXCHANGE : EFFECT_CHANGE","EFFECT_CHANGE"),
'配列の要素の書込みを記録しない':sub("        note_effect(check, target.place, EFFECT_CHANGE);\n",""),
'copy_elements を記録しない':sub("        note_effect(check, children[i], EFFECT_CHANGE);\n",""),
'extern(c) と署名だけの効果を記録しない':sub("    note_effect(check, place, EFFECT_CHANGE);\n    if (old.parent_aggregate)\n","    if (old.parent_aggregate)\n"),
'代わりの場所の効果を元の要素へ移さない':sub("static void effects_from_stand_in(","static void effects_from_stand_in_(",H)+[(H,"/* The effects of a call whose answer can stand","static void effects_from_stand_in(const Check *a, NLTypeId b, NLValueId c, NLValueId d, size_t e)\n{ (void)a; (void)b; (void)c; (void)d; (void)e; (void)effects_from_stand_in_; }\n/* The effects of a call whose answer can stand")],
'使い回した呼出しの効果を足さない':sub("        call_effects_again(caller, function, arguments, &found->effects);\n","        (void)call_effects_again;\n"),
'別の場所という前提を書かない':sub("static bool arguments_apart(const NLSemanticContext *c,","static bool arguments_apart_(const NLSemanticContext *c,",H)+[(H,"/* Whether the caller, and every body that is open","static bool arguments_apart(const NLSemanticContext *c, const NLFunctionEntry *f, const Lent *lent)\n{ (void)c; (void)f; (void)lent; (void)arguments_apart_; return true; }\n/* Whether the caller, and every body that is open")],
'借りている間の変更を断らない':sub('                return "an effect meets what the caller still uses";','                continue;',H),
'検査を通らない関数も「集め終えた」とする':sub("            (void)check_definition(&trial, d->function);\n","            { (void)check_definition(&trial, d->function); summary_of(all, d->function)->returns |= !summary_of(all, d->function)->effects.count; summary_complete(trial.context, d->function); }\n"),
'呼び先の効果を足さずに「集め終えた」とする':sub("    for (const Effect *e = log->newest; e && e->last > since; e = e->older) {\n        bool found","    for (const Effect *e = log->newest; e && e->last == log->clock; e = e->older) {\n        bool found",H),
'最初の道の関係だけを残す':sub("        relations_meet(&s->relations, &found, &all->failed);\n","",H),
'結果の引数を1つ取り違える':sub("            r.same = i + 1;","            r.same = (i + 1) % count + 1;",H),
'結果の範囲を1つ狭める':sub("        r.ranged = r.range.lower != all.lower","        if (r.range.lower < r.range.upper) ++r.range.lower;\n        r.ranged = r.range.lower != all.lower",H),
'直和の枝を1つ落とす':sub("        r.absent = v.variant ? 0 : v.absent_variants;","        r.absent = v.variant ? 0 : v.absent_variants | 1;",H),
'途中の return を出口に数えない':sub("    summary_exit(check, expression_id);\n",""),
'出口の一つで成り立てば残す（引数以下）':sub("    r.at_most &= o->at_most;","    r.at_most |= o->at_most;",H),
'来ない直和の枝かを確かめずに残す':sub("            if (!part_absent(to, &r.path))\n","            if (o)\n",H),
}
link=subprocess.run(['ninja','-C',B,'-t','commands','newlangc'],capture_output=True,text=True).stdout.splitlines()[-1]
def build(k):
    i,(n,E)=k; d=f'{M}{i}/'; shutil.rmtree(d,ignore_errors=True); shutil.copytree(S+'src',d+'src')
    for f,a,b in E:
        s=open(d+'src/'+f).read(); assert s.count(a)==1,(n,s.count(a),a); open(d+'src/'+f,'w').write(s.replace(a,b))
    r=subprocess.run(['gcc-14','-DNL_REUSE_ANSWERS=1','-I'+S+'include','-O1','-std=c17','-w','-c',d+'src/semantic_check.c','-o',d+'c.o'],capture_output=True,text=True)
    if r.returncode: return n,r.stderr[:500]
    l=link.replace(' -o newlangc',f' {d}c.o -o {d}newlangc')
    r=subprocess.run(l,shell=True,cwd=B,capture_output=True,text=True)
    return n,r.stderr[:500]
if __name__=='__main__':
    with ThreadPoolExecutor(4) as x:
        for n,e in x.map(build,enumerate(m.items())): print(n,e or 'ok')
