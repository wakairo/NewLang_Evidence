import re
def rep(s,a,b):
    assert s.count(a)>=1,a[:80]; return s.replace(a,b,1)
p='src/semantic_check.c'; s=open(p).read()
i=s.index('static bool run_body(Check *caller, NLCheckedNodeId call_id,\n'); j=s.index('{\n',i)+2
s=s[:i]+open('/tmp/w/nla.c').read()+s[j:]
s=rep(s,'''    nl_h_origin_take_body(caller->artifact, body.artifact, call_id, count);
    return true;
''','''    nl_h_origin_take_body(caller->artifact, body.artifact, call_id, count);
    if (!caller->definition && !nla_walked[body.body_function])
        nla_walked[body.body_function] = body.artifact;
    return true;
''')
s=rep(s,'''    nl_checked_destroy(definition.artifact);
    nl_semantic_destroy(c);
    return true;
''','''    nla_exits[function_id] &= !(definition.terminated && nl_control_exits_count(definition.artifact->exits) == 0);
    nl_checked_destroy(definition.artifact);
    nl_semantic_destroy(c);
    return true;
''')
s=rep(s,'static bool check_definition(Check *registration, size_t function_id)\n','static bool nla_check_definition(Check *registration, size_t function_id)\n')
k=s.index('NLCheckStatus nl_semantic_register_function_body(')
s=s[:k]+'''static bool nla_check(Check *, size_t);
static bool check_definition(Check *registration, size_t function_id)
{
    if (nla_defined[function_id]) return true;
    const Check pristine = *registration;
    const Check *const outer = nla_registration;
    if (!outer) nla_registration = &pristine;
    nla_busy[function_id] = true;
    nla_exits[function_id] = true;
    const bool ok = nla_check(registration, function_id);
    nla_defined[function_id] = ok && nla_exits[function_id]; /* every path passed */
    /* stays busy: one attempt for each callee */
    nla_registration = outer;
    return ok;
}
static bool nla_check(Check *registration, size_t function_id)
{
    if ((nla_mode() & 1) && nla_limit()) {
        Check trial = *registration;
        nla_over = false; nla_used = 0; nla_cap = nla_limit();
        const bool ok = nla_check_definition(&trial, function_id);
        nla_cap = 0;
        if (!nla_over) {
            if (!ok) inherit_check_diagnostic(registration, &trial);
            return ok;
        }
        ++nla_capped;
    }
    if (nla_mode() & 1)
        for (size_t level = 0; level < 1; ++level) {
            Check trial = *registration;
            const size_t before = nla_hits;
            nla_level = level;
            const bool ok = nla_check_definition(&trial, function_id);
            nla_level = SIZE_MAX;
            if (ok) return true;
            if (nla_hits == before) break;
            ++nla_retries;
        }
    return nla_check_definition(registration, function_id);
}

'''+s[k:]
s=rep(s,'''    return check_fragment(c, t, out, d, CHECK_EXPRESSION);''','''    if ((nla_mode() & 2) && nla_limit()) {
        nla_over = false; nla_used = 0; nla_cap = nla_limit();
        const NLCheckStatus s = check_fragment(c, t, out, d, CHECK_EXPRESSION);
        nla_cap = 0;
        if (!nla_over) return s;
        ++nla_capped;
    }
    if (nla_mode() & 2)
        for (size_t level = 0; level < 1; ++level) {
            const size_t before = nla_hits;
            memset(nla_walked, 0, sizeof nla_walked);
            nla_level = level;
            const NLCheckStatus s = check_fragment(c, t, out, d, CHECK_EXPRESSION);
            nla_level = SIZE_MAX;
            if (s == NL_CHECK_OK || nla_hits == before) return s;
            ++nla_retries;
        }
    return check_fragment(c, t, out, d, CHECK_EXPRESSION);''')
i=s.index('\nregister_function_unit(NLSemanticContext'); j=s.index('{\n',i)+2
s=s[:j]+'    memset(nla_defined, 0, sizeof nla_defined); memset(nla_busy, 0, sizeof nla_busy);\n'+s[j:]
s=rep(s,'''    if (conflicts(check, child, PLACE_CHANGE, ref, span))
        return false;''','''    if (nla_noallow) return true;
    if (conflicts(check, child, PLACE_CHANGE, ref, span))
        return false;''')
i=s.index('static bool element_change_allowed('); i=s.rindex('/* A Change of one',0,i); s=s[:i]+'static bool nla_noallow;\n'+s[i:]
open(p,'w').write(s)
p='include/newlang/checked.h'; s=open(p).read(); s=rep(s,'    bool body_backed;\n','    bool body_backed;\n    bool summarised;\n'); open(p,'w').write(s)
p='src/checked.c'; s=open(p).read()
m=re.search(r'void nl_checked_destroy\(NLCheckedFragment \*(\w+)\)\n\{\n',s); v=m.group(1)
s=s[:m.start()]+'extern const NLCheckedFragment *nla_walked[4096] __attribute__((weak));\n'+s[m.start():m.end()]+f'    for (size_t w = 0; nla_walked && w < 4096 && {v}; ++w) if (nla_walked[w] == {v}) nla_walked[w] = NULL;\n'+s[m.end():]
open(p,'w').write(s)
p='src/semantic.c'; s=open(p).read()
s=rep(s,'\\"limit\\":','\\"hits\\":%zu,\\"retries\\":%zu,\\"capped\\":%zu,\\"why\\":[%zu,%zu,%zu,%zu,%zu],\\"limit\\":'); s=rep(s,'nlb.occ, nlb.file ?','nlb.occ, nla_hits, nla_retries, nla_capped, nla_why[0], nla_why[1], nla_why[2], nla_why[3], nla_why[4], nlb.file ?')
s=rep(s,'__attribute__((destructor)) static void nlb_z','extern size_t nla_hits, nla_retries, nla_capped, nla_why[8];\n__attribute__((destructor)) static void nlb_z'); open(p,'w').write(s)
p='src/c17_copy_call_internal.h'; s=open(p).read()
s=rep(s,'''    if (!body || body->context != c || body->h_origin != f->h_origin ||
        !decl->body || body->body_owner != decl->body || !decl->body->syntax ||
        body->source != decl->body->source ||
        nl_syntax_tree_source(decl->body->syntax) != body->source ||''','''    const bool nla = call->summarised;
    if ((!nla && (!body || body->context != c || body->h_origin != f->h_origin ||
        !decl->body || body->body_owner != decl->body || !decl->body->syntax ||
        body->source != decl->body->source ||
        nl_syntax_tree_source(decl->body->syntax) != body->source)) ||''')
s=rep(s,'''        if (!first || first + i > c->binding_count)
            return false;
''','''        if (nla) { arg = actual->next_argument; continue; }
        if (!first || first + i > c->binding_count)
            return false;
''')
s=rep(s,'''    if (arg || ++frame->calls > f->body_count ||''','''    if (nla) {
        for (size_t i = 0; i < plan->count; ++i)
            if (plan->functions[i].id == call->function) return !arg;
        return false;
    }
    if (arg || ++frame->calls > f->body_count ||''')
open(p,'w').write(s)
