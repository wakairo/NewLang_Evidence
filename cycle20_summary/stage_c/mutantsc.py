import sys,os,subprocess,json,shutil,collections
from concurrent.futures import ThreadPoolExecutor
S='/home/user/w/wt_c20/';B='/home/user/w/d18/k_needed/';M='/tmp/mutc/'
T='told_call_internal.h'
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
'借りている間の変更を断らない':sub('                refused = "an effect meets what the caller still uses";','                continue;',H),
'呼び先の効果を足さずに「集め終えた」とする':sub("    for (const Effect *e = log->newest; e && e->last > since; e = e->older) {\n        bool found","    for (const Effect *e = log->newest; e && e->last == log->clock; e = e->older) {\n        bool found",H),
'最初の道の関係だけを残す':sub("        relations_meet(&s->relations, &found, &all->failed);\n","",H),
'結果の引数を1つ取り違える':sub("            r.same = i + 1;","            r.same = (i + 1) % count + 1;",H),
'結果の範囲を1つ狭める':sub("        r.ranged = r.range.lower != all.lower","        if (r.range.lower < r.range.upper) ++r.range.lower;\n        r.ranged = r.range.lower != all.lower",H),
'直和の枝を1つ落とす':sub("        r.absent = v.variant ? 0 : v.absent_variants;","        r.absent = v.variant ? 0 : v.absent_variants | 1;",H),
'途中の return を出口に数えない':sub("    summary_exit(check, expression_id, false);\n",""),
'出口の一つで成り立てば残す（引数以下）':sub("    r.at_most &= o->at_most;","    r.at_most |= o->at_most;",H),
'来ない直和の枝かを確かめずに残す':sub("            if (!part_absent(to, &r.path))\n","            if (o)\n",H),
# 段C
'伝えた効果を当てない':sub("    if (told && !told_effects(check, function, values, s->span))","    if (told && 0 && !told_effects(check, function, values, s->span))"),
'最初の効果だけを当てる':sub("    for (size_t i = 0; ok && i < s->effects.count; ++i)","    for (size_t i = 0; ok && i < s->effects.count && i < 1; ++i)",T),
'効果を呼ぶ側の記録に足さない（直和の結び直しも含めて場所だけ変える）':sub("    note_effect(check, place, EFFECT_CHANGE);\n    if (old.parent_aggregate)\n","    if (!told_body(c, check->body_function)) note_effect(check, place, EFFECT_CHANGE);\n    if (old.parent_aggregate)\n"),
'前提を確かめない':sub("    const char *const refused = summary_refuses(check, f, s, &lent, span);","    const char *const refused = summary_refuses(check, f, s, &lent, span) && lent.failed ? \"\" : NULL;",T),
'名前の無い効果を無視する':sub('    if (!s->unused && s->effects.unknown)\n        s->unused = "an effect has no name";\n','',H),
'配列の入替えを、無い物とする':sub("        if (s->effects.effects[i].kind != EFFECT_CHANGE)\n            return true;","        if (s->effects.effects[i].kind != EFFECT_CHANGE)\n            s->effects.effects[i--] = s->effects.effects[--s->effects.count];",T),
'範囲の上を1つ小さくする':sub(".upper = r->range.upper};",".upper = r->range.upper - (r->range.upper > r->range.lower)};",T),
'以下と以上を取り違える':sub('body_order(&out, "<=", r->at_most, &known);','body_order(&out, ">=", r->at_most, &known);',T)+[(T,'body_order(&out, ">=", r->at_least, &known);','body_order(&out, "<=", r->at_least, &known);')],
'戻った後に、試しの要約を残す':sub("""        if (s)
            summary_forget(s);""","""        (void)s;"""),
'戻る時に、呼び先の要約を使い続ける':sub("            passes = try_definition(check, d->function, false, !always, true,\n                                    &trial);","            passes = try_definition(check, d->function, true, true, &trial) || try_definition(check, d->function, false, true, &trial);"),
'上限で止まった試しを、通ったとする':sub("    const bool passes = plain ? check_definition_searching(trial, function)\n                              : check_definition(trial, NULL, function);","    const bool passes = (telling ? check_definition_searching(trial, function) : check_definition(trial, NULL, function)) || trial->status == NL_CHECK_RESOURCE_LIMIT;"),
'証明の不足を、通ったとする':sub("    const bool passes = plain ? check_definition_searching(trial, function)\n                              : check_definition(trial, NULL, function);","    const bool passes = (telling ? check_definition_searching(trial, function) : check_definition(trial, NULL, function)) || (telling && trial->status == NL_CHECK_ANALYSIS_PRECISION_LIMIT);"),
'ptr を作ったことに印を付けない':sub('        note_unnamed_effect(check);\n',''),
'断った定義を、通ったと書く':sub("        } else {\n            *refused = d;","        } else {\n            unit->checked[d - declarations] = true;\n            *refused = d;"),
'断った結果を、呼び先のある定義でも使い回す':sub("            unit->early_alone = calls == CALLS_NONE;","            unit->early_alone = true;"),
'断った普通の検査を、最初でない定義でも使い回す':sub("    if (early && first) {","    if (early) {"),
}
if len(sys.argv)>1: m=dict(list(m.items())[int(sys.argv[1]):int(sys.argv[1])+1])
off=int(sys.argv[1]) if len(sys.argv)>1 else 0
link=subprocess.run(['ninja','-C',B,'-t','commands','newlangc'],capture_output=True,text=True).stdout.splitlines()[-1]
def build(k):
    i,(n,E)=k; d=f'{M}{i}/'; shutil.rmtree(d,ignore_errors=True); shutil.copytree(S+'src',d+'src')
    for f,a,b in E:
        s=open(d+'src/'+f).read(); assert s.count(a)==1,(n,s.count(a),a); open(d+'src/'+f,'w').write(s.replace(a,b))
    r=subprocess.run(['gcc-14','-DNL_REUSE_ANSWERS=1','-DNL_SUMMARY_RETURN=RETURN_NEEDED','-I'+S+'include','-O1','-std=c17','-w','-c',d+'src/semantic_check.c','-o',d+'c.o'],capture_output=True,text=True)
    if r.returncode: return n,r.stderr[:500]
    l=link.replace(' -o newlangc',f' {d}c.o -o {d}newlangc')
    r=subprocess.run(l,shell=True,cwd=B,capture_output=True,text=True)
    return n,r.stderr[:500]
ONLY=set(map(int,sys.argv[2:]))
if __name__=='__main__':
    with ThreadPoolExecutor(4) as x:
        for n,e in x.map(build,((i+off,x) for i,x in enumerate(m.items()) if not ONLY or i in ONLY)): print(n,e or 'ok')
