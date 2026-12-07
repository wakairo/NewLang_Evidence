#include "newlang/checked.h"
#include "newlang/parser.h"
#include <stdio.h>

static void package(const NLSemanticContext *c, NLCheckedResult r)
{
    NLSemanticValueView v;
    if (!nl_semantic_value_view(c, r.value, &v))
        return;
    printf(" type=%zu value=%zu known=%u scalar=%zu", r.type, r.value,
           (unsigned)v.scalar_known, v.scalar_value);
    for (size_t i = 0; i < v.field_count; ++i) {
        NLSemanticValueView field;
        if (nl_semantic_value_view(c, v.fields[i], &field))
            printf(" [%zu:%zu,%zu,%u,%zu]", i, v.fields[i], field.type,
                   (unsigned)field.scalar_known, field.scalar_value);
    }
}

static void observe(const NLCheckedFragment *f)
{
    const NLSemanticContext *c = nl_checked_context(f);
    for (size_t id = 1; id <= nl_checked_node_count(f); ++id) {
        const NLCheckedNodeView *v = nl_checked_node_view(f, id);
        const NLCheckedFragment *body = nl_checked_call_body(f, id);
        if (body) {
            printf("call %zu argc=%zu", v->function, v->argument_count);
            if (v->result_count == 1)
                package(c, v->results[0]);
            puts("");
            for (NLCheckedNodeId arg = v->first_argument; arg;) {
                const NLCheckedNodeView *a = nl_checked_node_view(f, arg);
                printf("  actual param=%zu", a->parameter_type);
                if (a->result_count == 1)
                    package(c, a->results[0]);
                puts("");
                arg = a->next_argument;
            }
            observe(body);
        }
        if (v->field.present) {
            printf("field kind=%d base=%zu index=%zu parent=%zu child=%zu facts=%zu/%zu ids=%zu/%zu scope=%zu\n",
                   v->kind, v->field.base, v->field.index, v->field.parent,
                   v->field.child, v->field.child_fact, v->field.child_post_fact,
                   v->field.old_value, v->field.new_value, v->loan.scope);
        }
    }
}

int main(int argc, char **argv)
{
    if (argc != 2)
        return 2;
    NLSource *source = NULL, *entry = NULL;
    NLParser *parser = NULL, *entry_parser = NULL;
    NLSyntaxTree *tree = NULL, *expression = NULL;
    NLSemanticContext *c = NULL;
    NLCheckedFragment *artifact = NULL;
    NLParseDiagnostic pd = {0};
    NLFunctionUnitDiagnostic ud = {0};
    NLCheckDiagnostic cd = {0};
    int ok = 0;
    if (nl_source_load(argv[1], &source) || nl_parser_create(source, &parser)) {
        ok = 2;
        goto end;
    }
    const NLParseStatus parsed = nl_parser_parse_function_unit(parser, &tree, &pd);
    printf("SOURCE %d %s\n", parsed, pd.diagnostic.code ? pd.diagnostic.code : "-");
    if (parsed)
        goto end;
    const NLSyntaxTree *unit[] = {tree};
    if (nl_semantic_create(&c)) {
        ok = 2;
        goto end;
    }
    const NLCheckStatus registered = nl_semantic_register_function_unit(c, unit, 1, &ud);
    printf("REGISTRATION %d %s\n", registered,
           ud.diagnostic.diagnostic.code ? ud.diagnostic.diagnostic.code : "-");
    if (registered)
        goto end;
    if (nl_source_create("main()", 6, "actual-entry", &entry) ||
        nl_parser_create(entry, &entry_parser) ||
        nl_parser_parse_expression_fragment(entry_parser, &expression, NULL)) {
        ok = 2;
        goto end;
    }
    const NLCheckStatus checked = nl_semantic_check_expression(c, expression, &artifact, &cd);
    printf("ACTUAL %d %s\n", checked, cd.diagnostic.code ? cd.diagnostic.code : "-");
    if (!checked) {
        printf("OWNED %d\n", nl_checked_proof_class(artifact));
        observe(artifact);
    }
end:
    nl_checked_destroy(artifact);
    nl_syntax_tree_destroy(expression);
    nl_parser_destroy(entry_parser);
    nl_source_destroy(entry);
    nl_semantic_destroy(c);
    nl_syntax_tree_destroy(tree);
    nl_parser_destroy(parser);
    nl_source_destroy(source);
    return ok;
}
