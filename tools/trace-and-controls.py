"""Read-only observations and one omitted relation at a time in a test-only copy."""
from pathlib import Path
import sys

root=Path(sys.argv[1])/'src'
p=root/'semantic_check.c'
data=p.read_text()
h=root/'h_origin_internal.c'
history=h.read_text()

def replace(text,old,new):
    assert text.count(old)==1,old
    return text.replace(old,new)

marker='static NLCheckedNodeId binding_use(Check *check, NLSymbolId symbol,'
helper=r'''static bool f29_mode(const char *name)
{
    const char *mode = getenv("F29_CARRIER_MODE");
    return mode && !strcmp(mode, name);
}

static size_t f29_backing(const NLSemanticContext *c, NLValueId v)
{
    NLSemanticValueView package, member;
    return nl_semantic_value_view(c, v, &package) && package.field_count == 2 &&
           nl_semantic_value_view(c, package.fields[0], &member)
               ? member.allocation_region : 0;
}

'''
data=replace(data,marker,helper+marker)
key='''        if (conflicts(check, binding.place, PLACE_END, 0, span)) {
            return 0;
        }
        nl_sum_detach(c, binding.place);'''
data=replace(data,key,r'''        if (c->types[binding.type - 1].one_backing_target)
            fprintf(stderr, "F29 binding_check at=%zu symbol=%s value=%zu backing=%zu place=%zu\n",
                    span.start_byte, c->bindings[symbol - 1].name,
                    (size_t)binding.value, f29_backing(c, binding.value),
                    (size_t)binding.place);
        if (conflicts(check, binding.place, PLACE_END, 0, span)) {
            return 0;
        }
        if (c->types[binding.type - 1].one_backing_target)
            fprintf(stderr, "F29 binding_permit at=%zu symbol=%s value=%zu backing=%zu\n",
                    span.start_byte, c->bindings[symbol - 1].name,
                    (size_t)binding.value, f29_backing(c, binding.value));
        nl_sum_detach(c, binding.place);''')
key='''    if (!host(check, nl_sem_clone(c, &check->artifact->owner_entry), span))
        return false;'''
data=replace(data,key,r'''    fprintf(stderr, "F29 owner_entry at=%zu root=%zu inc=%zu alloc=%zu domain=%zu\n",
            span.start_byte, (size_t)f.place, (size_t)f.incarnation,
            (size_t)root.placement.region, (size_t)domain.domain);
'''+key)
key='''    free(scratch.nodes);
    free(scratch.issued);
    nl_semantic_destroy(expected);
    if (!valid) {
        if (status == NL_CHECK_OUT_OF_MEMORY ||'''
data=replace(data,key,r'''    fprintf(stderr, "F29 frame at=%zu selected=%zu/%zu peer=%zu/%zu returning=%u valid=%u\n",
            span.start_byte, (size_t)selected, f29_backing(before, selected),
            (size_t)peer, f29_backing(before, peer), (unsigned)returning,
            (unsigned)valid);
'''+key)
key='''    return host(check,
                nl_h_owner_select(check->artifact, id,
                                  (NLOwnerReplay){choice->arm, replay}),
                span)'''
data=replace(data,key,r'''    fprintf(stderr, "F29 select at=%zu arm=%zu left=%zu/%zu right=%zu/%zu representative=%zu/%zu actual=%zu/%zu\n",
            span.start_byte, choice->arm, (size_t)result[0].value,
            f29_backing(edges[0]->context, result[0].value),
            (size_t)result[1].value, f29_backing(edges[1]->context, result[1].value),
            normal ? (size_t)conditional->results[0].value : 0,
            normal ? f29_backing(edges[normal_result_arm]->context,
                                 conditional->results[0].value) : 0,
            (size_t)actual.value, f29_backing(c, actual.value));
    if (f29_mode("join")) {
        fprintf(stderr, "F29 omitted join-select at=%zu\n", span.start_byte);
        return id;
    }
    if (f29_mode("join-other")) {
        fprintf(stderr, "F29 substituted real opposite arm at=%zu\n", span.start_byte);
        return host(check, nl_h_owner_select(check->artifact, id,
                                              (NLOwnerReplay){1 - choice->arm, replay}), span)
                   ? id : 0;
    }
'''+key)
key='''    if (!body.symbolic_domains && !body.symbolic_owner_values &&
        (predicate_result || widening_result || scalar_unit_result ||'''
data=replace(data,key,r'''    if (f29_mode("world") && grant_result && !body.symbolic_domains &&
        !body.symbolic_owner_values)
        fprintf(stderr, "F29 omitted world-seal at=%zu\n", call_span.start_byte);
    if (!(f29_mode("world") && grant_result) &&
        !body.symbolic_domains && !body.symbolic_owner_values &&
        (predicate_result || widening_result || scalar_unit_result ||''')
key='''    nl_h_custody_commit(caller->artifact, body.artifact, NL_CUSTODY_BODY,
                        count);
    nl_h_origin_take_body(caller->artifact, body.artifact, call_id, count);'''
data=replace(data,key,r'''    if (f29_mode("ordinary") && !strcmp(function->name, "relay")) {
        fprintf(stderr, "F29 omitted ordinary-body-commit at=%zu\n", call_span.start_byte);
    } else {
        nl_h_custody_commit(caller->artifact, body.artifact, NL_CUSTODY_BODY, count);
    }
    nl_h_origin_take_body(caller->artifact, body.artifact, call_id, count);''')
p.write_text(data)
start='''    if (status == NL_CHECK_OK) {
        e->first_exit = first;
        e->exit_count = count;
    }
    return status;
}'''
history=replace(history,start,r'''    if (status == NL_CHECK_OK) {
        const char *control = getenv("F29_CARRIER_MODE");
        const bool omit = control && !strcmp(control, "early");
        fprintf(stderr, "F29 projected_returns choice=%zu first=%zu count=%zu recorded=%u\n",
                (size_t)id, first, count, (unsigned)!omit);
        if (!omit) {
            e->first_exit = first;
            e->exit_count = count;
        }
    }
    return status;
}''')
h.write_text(history)
