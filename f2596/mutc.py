import sys,subprocess,shutil,os,re
from concurrent.futures import ThreadPoolExecutor
F='src/function_summary_internal.h'; C='src/semantic_check.c'; L='src/effect_log_internal.h'
M=[('出口は最初だけ',F,"    if (draft->leaves) {\n        relations_meet(&draft->exits, &found, failed);\n        free(found.parts);","    if (draft->leaves) {\n        free(found.parts);"),
('出口は最後だけ',F,"        relations_meet(&draft->exits, &found, failed);\n        free(found.parts);\n    } else {\n        draft->exits = found;","        free(draft->exits.parts);\n        draft->exits = found;\n    } else {\n        draft->exits = found;"),
('検査の道は最初だけ（Pの一番薄い所）',F,"        relations_meet(&s->relations, &found, &all->failed);\n        free(found.parts);","        free(found.parts);"),
('範囲を片方だけ',F,"    r.range = nl_integer_range_hull(r.range, o->range);",""),
('同じ引数を片方で決める',F,"    if (r.same != o->same)\n        r.same = 0;",""),
('以下を合わせず足す',F,"    r.at_most &= o->at_most;","    r.at_most |= o->at_most;"),
('以上を合わせず足す',F,"    r.at_least &= o->at_least;","    r.at_least |= o->at_least;"),
('枝を片方で決める',F,"    r.variant = r.variant == o->variant ? r.variant : 0;",""),
('来ない枝を足す',F,"    r.absent = variants_absent(r.variant, r.absent) &","    r.absent = variants_absent(r.variant, r.absent) |"),
('無い相手を「来ない枝」とみなす',F,"            if (!part_absent(to, &r.path))\n                r = relation_meet(r, o);","            if (o || (part_absent(to, &r.path), false)) r = relation_meet(r, o);"),
('大小を逆に',F,"        if (same || number_at_most(check, id, other, ends))","        if (same || number_at_most(check, other, id, ends))"),
('効果の時刻をまたぐ',F,"    for (const Effect *e = log->newest; e && e->last > since; e = e->older) {\n        bool found","    for (const Effect *e = log->newest; e && e->last > since + 1; e = e->older) {\n        bool found"),
('使い回しで効果を足さない',C,"        call_effects_again(caller, function, arguments, &found->effects);\n","        if (!call_id) call_effects_again(caller, function, arguments, &found->effects);\n"),
('代わりの物の効果を戻さない',C,"        effects_from_stand_in(&body, function->parameters[i], spans[i],\n                              one_result(caller, arguments[i]), since);\n","        if (!call_id) effects_from_stand_in(&body, function->parameters[i], spans[i],\n                              one_result(caller, arguments[i]), since);\n"),
('swapの2つ目',C,"            note_effect(check, other, EFFECT_CHANGE);\n",""),
('copy_elements',C,"        note_effect(check, children[i], EFFECT_CHANGE);\n",""),
('配列の入替えを変更とする',C,"                        heap_exchange ? EFFECT_EXCHANGE : EFFECT_CHANGE);","                        EFFECT_CHANGE);"),
('storeとreplaceの効果',C,"            note_effect(check, place,\n                        heap_exchange ? EFFECT_EXCHANGE : EFFECT_CHANGE);\n",""),
('Cと再帰の効果',C,"    note_effect(check, place, EFFECT_CHANGE);\n    if (old.parent_aggregate)","    if (old.parent_aggregate)"),
('ぶつからない前提を外す',F,"    return a != b && (x.kind","    return false && a != b && (x.kind"),
('重なりの照合を欄までしない',F,"            if (nl_fixed_overlap(c, parts ? p.fixed_fields[i] : a->place,\n                                 others ? q.fixed_fields[j] : b->place))","            if ((parts ? p.fixed_fields[i] : a->place) ==\n                                 (others ? q.fixed_fields[j] : b->place))"),
('名前の無い効果を忘れる',F,"        set->unknown |= !found;","        (void)found;"),
('配列の要素を1つにする',L,"                          ? EFFECT_ELEMENT\n                          : p->parent_field_index;","                          ? p->parent_field_index\n                          : p->parent_field_index;"),
('欄を1つ上に丸めず奥を捨てる',F,"    out->depth = path->depth - lent->path.depth;","    out->depth = path->depth - lent->path.depth; if (out->depth > 1) out->depth = 1, out->steps[0] = path->steps[path->depth-1]; if (out->depth == 1) { out->steps[0] = path->steps[path->depth-1]; return true; }"),
('空の戻りを数えない',F,"    if (!draft || (check->paths && check->paths->impossible))","    if (!draft || (check->paths && check->paths->impossible) || (check->terminated))"),
('来ない出口を全部の物とする',F,"    if (given.value && nl_integer_unentered(c->values[given.value - 1]))\n        return;",""),
]
S0=os.environ['SRC']; RET=os.environ.get('RET','needed'); T='src/told_call_internal.h'
A=[('T事実:以下を逆に',T,'body_order(&out, "<=", r->at_most','body_order(&out, ">=", r->at_most'),
('T事実:以上を逆に',T,'body_order(&out, ">=", r->at_least','body_order(&out, "<=", r->at_least'),
('T同じ引数を隣にする',T,'"p%zu}", r->same - 1','"p%zu}", r->same % f->count'),
('T範囲の上を下に',T,'.upper = r->range.upper','.upper = r->range.lower'),
('T範囲の道をずらす',T,'? v->fields[r->path.steps[k]]','? v->fields[0]'),
('T効果を当てない',T,'for (size_t i = 0; ok && i < s->effects.count; ++i)','for (size_t i = 0; ok && i + 1 < s->effects.count; ++i)'),
('T効果を最初の相手だけ',T,'            if (lent.places[j].parameter == s->effects.effects[i].parameter) {','            if (j == 0 && lent.places[j].parameter == s->effects.effects[i].parameter) {'),
('T前提を見ない',T,'bool ok = !refused;\n    if (refused)','bool ok = true;\n    if (refused && !span.start_byte)'),
('T直和の結びを直さない',T,'                if (ok)\n                    refresh_sum_bindings','                if (!ok)\n                    refresh_sum_bindings'),
('T範囲の端の要素を忘れない',T,'i >= lent->end))','i + 1 >= lent->end))'),
('T配列の要素の中を忘れない',T,'return (inside && step == EFFECT_ELEMENT) ||','return inside ||'),
('T入替えのある関数も要約で',T,'if (s->effects.effects[i].kind != EFFECT_CHANGE)','if (s->effects.effects[i].kind == (EffectKind)99)'),
('T使えない要約も使う',T,'if (s->unused || !s->returns)','if (!s->returns)'),
('T返らない関数も要約で',T,'if (s->unused || !s->returns)','if (s->unused)'),
('T書けるかを見ない',T,'return element_change_allowed(check, place, lent->value, span) &&','(void)lent; return'),
('T持ち主全体の効果を通す',T,'if (c->types[c->places[place - 1].type - 1].view.owns_heap) {','if (!place && c) {'),
('R上限で止まったのを足りたと読む',C,'    const bool passes = plain ? check_definition_searching(trial, function)\n                              : check_definition(trial, NULL, function);','    const bool passes = (plain ? check_definition_searching(trial, function) : check_definition(trial, NULL, function)) || trial->status == NL_CHECK_ANALYSIS_PRECISION_LIMIT;'),
('R断った物も検査ずみとする',C,'            unit->checked[d - declarations] = true;\n        } else {','            unit->checked[d - declarations] = true;\n        } else {\n            unit->checked[d - declarations] = true;'),
('R復帰せず通す',C,'            passes = try_definition(check, d->function, false, !always, true,\n                                    &trial);','            passes = try_definition(check, d->function, false, !always, true, &trial) || true;'),
('R断った試しの要約を残す',C,'    if (!passes || !kept) {','    if (!kept) {'),
('R試した時の答えを次も使う',C,'    CallAnswers answers = {0};\n    *trial = *check;','    static CallAnswers answers;\n    *trial = *check;'),
('R特別なくり返しでも決める',C,'        if (all->specialized ||\n            (wide','        if ((wide'),
('RCへのptrの印を外す',C,'        note_unnamed_effect(check);\n        const NLTypeId type',"        const NLTypeId type"),
('R来ない出口の印を外す',F,"    if (check->paths && check->paths->impossible) {\n        note_unnamed_effect(check);","    if (check->paths && check->paths->impossible) {"),
('R来ない答えの印を外す',F,"given.value - 1])) {\n        note_unnamed_effect(check);","given.value - 1])) {"),
('R来ない腕の記録を残す',C,'        if (arms)\n            *arms = before;\n    }\n    return passes;','        if (arms)\n            (void)before;\n    }\n    return passes;'),
('Rメモリ不足を通す',C,'        ok = !all->failed && !all->log.failed && !stopped &&\n             trial.status != NL_CHECK_OUT_OF_MEMORY;','        ok = true;'),
]
M+=A
# 段Cで字が変わった所
FIX={'来ない出口を全部の物とする':("    if (given.value && nl_integer_unentered(c->values[given.value - 1])) {\n        note_unnamed_effect(check);\n        return;\n    }",""),
'空の戻りを数えない':("    if (!draft)\n        return;\n    /* What an exit","    if (!draft || check->terminated)\n        return;\n    /* What an exit")}
only=[int(x) for x in sys.argv[1:]] or range(len(M)); E=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'
def sh(*a):
    q=subprocess.run(a,capture_output=True,text=True,cwd=E+'f2596'); return q.stdout+q.stderr[-300:]
d=os.environ['MU']
if not os.path.isdir(d): subprocess.run(f'mkdir {d}; cd {S0}; git archive HEAD | tar x -C {d}; cmake -S {d} -B {d}/b -G Ninja -DCMAKE_BUILD_TYPE=Release -DCMAKE_C_COMPILER=gcc-14 -DNEWLANG_FRONTEND_ONLY=ON -DBUILD_TESTING=OFF -DNEWLANG_SUMMARY_RETURN={RET} >/dev/null',shell=True)
for i in only:
    n,f,a,b=M[i]
    if n in FIX: a,b=FIX[n]
    for g in(F,C,L,T): shutil.copyfile(S0+'/'+g,d+'/'+g)
    s=open(d+'/'+f).read()
    if s.count(a)!=1: print(i,n,'!! 当てはまる所',s.count(a),flush=True); continue
    open(d+'/'+f,'w').write(s.replace(a,b)); q=subprocess.run(['ninja','-j2','-C',d+'/b','newlangc'],capture_output=True,text=True)
    if q.returncode: print(i,n,'組めない',re.findall('error:.*',q.stdout)[:2],flush=True); continue
    k=d+'/b/newlangc'
    HH=sh('python3','toldhand.py',k)
    B=sh('python3','toldfuzz.py',k,'4000','500000'); X=sh('python3','effects.py',k); Y=sh('python3',S0+'/tests/p2596/told.py',k)
    z=re.search(r"!!! 誤受理': (\d+)",B); e=re.search(r'誤受理 (\d+)',X)
    print(i,n,'| 乱数',z[1] if z else 0,'| 335組',e[1] if e else X[-150:],'| 手書き',(re.search(r'誤受理 (\d+)',HH) or [0,HH[-80:]])[1],'| Pの試験',len(re.findall('.+',Y)),Y[-90:].replace('\n',' '),flush=True)
