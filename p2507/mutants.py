import subprocess,os,sys,shutil
R='/home/user/NewLang_Compiler'; T='/home/user/w/mt'; B='/home/user/w/mb'
S='src/semantic_check.c'; C='src/c17_copy_call_internal.h'
M=[
('copy',"src/semantic.c","    return c->types[c->values[source - 1].type - 1].view.owns_heap","    return !c->types"),
('stays',S,"    if (!check->context->types[place - 1].view.owns_heap)\n        return true;\n    fail(","    if (place)\n        return true;\n    fail("),
('stays-change',S,"        if (first && !shared_payload(check, first, view(check, args[0])->span))\n            return false;\n",""),
('stays-read',S," || !shared_payload(check, ref, span))",")"),
('stays-field',S," ||\n        !heap_array_stays(check, evidence.type, s->span))",")"),
('release-type',S,"    if (!nl_heap_array_type(check->context, view(check, array)->type)) {","    if (0) {"),
('element-type',S,"    if (t->view.owns_heap)\n        return false;","" ),
('loop-param',S,"        if (check->context->types[value.type - 1].view.owns_heap) {","        if (0) {"),
('subspan-length',S,"    if (!full)\n        result.length_value = 0;\n",""),
('formal-length',"src/array4.c","    span->length_value = 0;\n",""),
('fresh-length',S,"!value.length_value) {","0) {"),
('target',S,"    if (kind != NL_TYPE_REF &&\n        check->context->types[target - 1].view.owns_heap) {","    if (0) {"),
('alloc',"src/allocated_node.c"," && !view.owns_heap &&"," &&"),
('refresh',S,"    while (c->places[place - 1].parent_aggregate)\n        place = c->places[place - 1].parent_aggregate;\n",""),
('transfer-end',"src/semantic.c","    if (status == NL_CHECK_OK)\n        nl_sem_end_value(c, source);\n    return status;","    return status;"),
('sum-payload',"src/semantic.c","            if (c->types[payload - 1].view.owns_heap &&","            if (0 &&"),
('array-elem',"src/array4.c","           !c->types[element - 1].view.owns_heap &&\n",""),
('product-member',"src/fixed_field.c","           (!c->types[type - 1].view.owns_heap &&\n","           (1 &&\n"),
('edge-owner',S,"            return v->owner_place <= places &&\n                   edge->places[v->owner_place - 1].current_value == id;","            return places + 1;"),
('edge-loose',S,"            return id == result && v->carrier == NL_CARRIER_LOOSE;","            return result + 1;"),
('edge-new',S,"              edge_keeps(edge, entry->place_count, result, i + 1)))","              true))"),
('edge-ended',S,"            edge_keeps(edge, 0, result, i + 1))\n            continue;","            true)\n            continue;"),
('exit-return',S,"        !end_operands(check, NULL, value.results, value.result_count,\n                      syntax->span))","        false)"),
('exit-loop',S,"        !end_operands(check, loop, results, count, syntax->span))","        false)"),
('exit-caller',S,"i < check->function_value_prefix &&\n                                !binding_of(c, check->function_binding_floor,\n                                            i + 1, false)","false"),
('exit-moved',S,"!binding_of(c, check->function_binding_floor,\n                                            i + 1, false)","true"),
('exit-outer',S,"i < entry->value_count &&\n                                entry->values[i].carrier == NL_CARRIER_LOOSE &&","false &&"),
('exit-outer-bound',S,"!binding_of(entry, 0, i + 1, true)","true"),
('exit-model',S,"            kept |= c->regions[j].definition_allocation == i + 1;","            kept |= false;"),
('exit-loop-end',S,"!(package && edge_keeps(b, 0, e->values[0].value, j + 1))","true"),
('exit-loop-first',S,"(!package && j + 1 == value)","j + 1 == value"),
('keep-lengths',S,"    if (!before || !joined ||\n","    return;\n    if (!before || !joined ||\n"),
('limit',C,'PTRDIFF_MAX / size)','SIZE_MAX / size)'),
('empty',C,'(length - 1 < PTRDIFF','(length <= PTRDIFF'),
('fail',C,'"    return !length || array->data;\\n"','"    return 1;\\n"'),
('empty-some',C,'"    return !length || array->data;\\n"','"    return array->data != NULL;\\n"'),
('release-empty',C,'"    if (array.length)\\n"','""'),
('point-field',"src/integer_guard.c","(loan->field.present && !span.span_open)","loan->field.present"),
('heap-field',S,"           !whole.parent_sum && nl_ordinary_copy_product_type(c, whole.type);","           false;"),
]
want=sys.argv[1:]
subprocess.run(f"mkdir -p {T}; cd {R}; git ls-files -z | xargs -0 cp --parents -u -t {T}",shell=True,check=True)
if not os.path.isdir(B): subprocess.run(['cmake','-S',T,'-B',B,'-DCMAKE_BUILD_TYPE=RelWithDebInfo','-DBUILD_TESTING=OFF'],check=True,capture_output=True)
for n,f,o,w in M:
    if want and n not in want: continue
    s=open(f'{R}/{f}').read()
    if s.count(o)!=1: print(n,'MISMATCH',s.count(o)); continue
    open(f'{T}/{f}','w').write(s.replace(o,w))
    b=subprocess.run(['cmake','--build',B,'-j3','--target','newlangc'],capture_output=True,text=True)
    if b.returncode: print(n,'BUILD',[l for l in b.stdout.split('\n')+b.stderr.split('\n') if 'error' in l][:2])
    else:
        out=[]
        for t in ('exits.py','run.py','forms.py'):
            q=subprocess.run(['python3','-B',f'{R}/tests/p2507/{t}',B+'/newlangc','gcc-14','none'],capture_output=True,text=True)
            out.append('ok' if q.returncode==0 else 'KILLED '+q.stderr.strip().split('\n')[-1][:170])
        q=subprocess.run(['python3','/home/user/w/fuzz/heapfuzz.py',B+'/newlangc','500000','1200'],capture_output=True,text=True)
        if 'exit' in n: out.append(subprocess.run(['python3','/home/user/w/ed/gen.py',B+'/newlangc'],capture_output=True,text=True).stdout[-200:])
        out.append([l for l in q.stdout.split('\n') if 'FALSE' in l]+['CRASH' in q.stdout])
        print(n,out,flush=True)
    open(f'{T}/{f}','w').write(s)
