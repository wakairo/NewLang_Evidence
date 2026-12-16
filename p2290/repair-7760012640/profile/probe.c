#include "semantic_check.h"
#include "semantic_internal.h"

static bool report_result(NLSemanticContext *context, const NLSource *source,
                          NLCheckedFragment *artifact)
{
    CHECK(artifact && nl_checked_context(artifact) == context);
    CHECK(nl_checked_source(artifact) == source);
    const NLCheckedNodeView *root =
        nl_checked_node_view(artifact, nl_checked_root(artifact));
    CHECK(root);
    printf("root=%d results=%zu", root->kind, root->result_count);
    for (size_t i = 0; i < root->result_count; ++i) {
        NLSemanticTypeView type;
        NLSemanticValueView value;
        CHECK(nl_semantic_type_view(context, root->results[i].type, &type));
        CHECK(nl_semantic_value_view(context, root->results[i].value, &value));
        CHECK(value.type == root->results[i].type);
        printf(" type=%d known=%d value=%zu free=%d", type.kind,
               value.scalar_known, (size_t)value.scalar_value,
               value.dependencies == NL_DEPENDENCY_FREE &&
                   !value.value_dependency_count && !value.reference.place &&
                   !value.reference_count);
    }
    const NLCheckedNodeView *tail =
        nl_checked_node_view(artifact, root->tail);
    if (tail && tail->kind == NL_CHECKED_NUMERIC_CONVERSION) {
        const NLCheckedNodeView *operand =
            nl_checked_node_view(artifact, tail->first_argument);
        NLSemanticValueView value;
        CHECK(operand && operand->result_count == 1 &&
              nl_semantic_value_view(context, operand->results[0].value, &value));
        NLSemanticTypeView type;
        CHECK(nl_semantic_type_view(context, value.type, &type));
        printf(" operand_type=%d operand_known=%d operand=%zu",
               type.kind, value.scalar_known, (size_t)value.scalar_value);
    }
    puts("");
    return true;
}

static bool probe(const char *path, TestEntry parse_entry, TestEntry check_entry,
                  bool seed, bool body)
{
    NLSource *source = NULL;
    NLParser *parser = NULL;
    NLSyntaxTree *tree = NULL;
    NLSemanticContext *context = NULL;
    NLCheckedFragment *owner = NULL;
    NLParseDiagnostic p = {0};
    NLCheckDiagnostic d = {0};
    CHECK(nl_source_load(path, &source) == NL_SOURCE_OK);
    CHECK(nl_parser_create(source, &parser) == NL_PARSE_OK);
    NLParseStatus parsed = test_parse(parse_entry)(parser, &tree, &p);
    printf("parse=%d %s\n", parsed, p.diagnostic.code ? p.diagnostic.code : "-");
    if (parsed != NL_PARSE_OK) {
        CHECK(!tree && nl_parse_diagnostic_render(stderr, source, &p));
        nl_parser_destroy(parser);
        nl_source_destroy(source);
        return true;
    }
    nl_parser_destroy(parser);

    CHECK(nl_semantic_create(&context) == NL_CHECK_OK);
    if (seed) {
        NLSymbolId symbol;
        const NLTypeId usize = nl_semantic_core_type(context, NL_TYPE_USIZE);
        CHECK(nl_semantic_seed_scalar(context, "stored",
                                      (NLScalarValue){usize, true, 42},
                                      &symbol) == NL_CHECK_OK);
        CHECK(nl_semantic_seed_value(context, "input", usize, NL_DEPENDENCY_FREE,
                                      &symbol) == NL_CHECK_OK);
    }
    TestState before;
    CHECK(test_state(context, &before));
    NLCheckStatus checked = body
        ? nl_sem_check_function_block(
            context, tree, (NLFunctionBoundary){
                .result = nl_semantic_core_type(context, NL_TYPE_U8),
            }, &owner, &d)
        : test_check(check_entry)(context, tree, &owner, &d);
    printf("check=%d %s default_prelude_functions=%zu owner=%s\n", checked,
           d.diagnostic.code ? d.diagnostic.code : "-", before.counts.functions,
           owner ? "owned" : "empty");
    if (checked == NL_CHECK_OK) {
        CHECK(!d.diagnostic.code && report_result(context, source, owner));
    } else {
        CHECK(!owner && test_unchanged(context, &before));
        puts("failed CHECK preserved context and empty owner");
        if (d.diagnostic.code)
            CHECK(nl_check_diagnostic_render(stderr, source, &d));
    }
    nl_checked_destroy(owner);
    nl_semantic_destroy(context);
    nl_syntax_tree_destroy(tree);
    nl_source_destroy(source);
    return true;
}

int main(int argc, char **argv)
{
    const TestEntry entries[] = {TEST_TYPE, TEST_EXPRESSION, TEST_BINDING,
                                TEST_LOAN, TEST_SOURCE};
    const char *names[] = {"type", "expression", "binding", "loan", "source"};
    if (argc < 4 || argc > 5)
        return 2;
    size_t parse = 5, check = 5;
    for (size_t i = 0; i < 5; ++i) {
        if (!strcmp(argv[1], names[i]))
            parse = i;
        if (!strcmp(argv[2], names[i]))
            check = i;
    }
    const bool body = !strcmp(argv[2], "body");
    if (body)
        check = 4;
    if (parse == 5 || check == 5 || (argc == 5 && strcmp(argv[4], "seed")))
        return 2;
    return probe(argv[3], entries[parse], entries[check], argc == 5, body) ? 0 : 1;
}
