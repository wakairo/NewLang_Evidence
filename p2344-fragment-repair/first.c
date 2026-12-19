#include "semantic_check.h"

static bool observe(const char *text, TestEntry entry)
{
    NLSource *source = NULL;
    NLParser *parser = NULL;
    NLSyntaxTree *tree = NULL;
    NLSemanticContext *context = NULL;
    NLCheckedFragment *artifact = NULL;
    NLCheckDiagnostic diagnostic = {0};
    TestState before;
    CHECK(nl_semantic_create(&context) == NL_CHECK_OK);
    CHECK(test_state(context, &before));
    CHECK(nl_source_create(text, strlen(text), "p2344-api", &source) == NL_SOURCE_OK);
    CHECK(nl_parser_create(source, &parser) == NL_PARSE_OK);
    CHECK(test_parse(entry)(parser, &tree, NULL) == NL_PARSE_OK);
    const NLSyntaxView *syntax = nl_syntax_node_view(nl_syntax_tree_root(tree));
    const NLCheckStatus status = test_check(entry)(context, tree, &artifact, &diagnostic);
    printf("%s %s parse=0 kind=%d check=%d artifact=%d diagnostic=%s",
           entry == TEST_SOURCE ? "SOURCE" : "P2", text, syntax->kind,
           status, artifact != NULL,
           diagnostic.diagnostic.code ? diagnostic.diagnostic.code : "<none>");
    if (status == NL_CHECK_OK) {
        const NLCheckedNodeView *node = nl_checked_node_view(artifact, nl_checked_root(artifact));
        CHECK(node != NULL && node->result_count == 1);
        NLSemanticValueView value;
        CHECK(nl_semantic_value_view(context, node->results[0].value, &value));
        printf(" kind=%d core-bool=%d known=%d value=%zu dependency-free=%d",
               node->kind, node->type == nl_semantic_core_type(context, NL_TYPE_BOOL),
               value.scalar_known, value.scalar_value, value.dependencies == NL_DEPENDENCY_FREE);
    } else {
        CHECK(test_unchanged(context, &before));
        printf(" context-preserved=1");
    }
    puts("");
    nl_checked_destroy(artifact);
    nl_semantic_destroy(context);
    nl_syntax_tree_destroy(tree);
    nl_parser_destroy(parser);
    nl_source_destroy(source);
    return true;
}

int main(void)
{
    return !(observe("true", TEST_SOURCE) && observe("false", TEST_SOURCE) &&
             observe("u8(73)", TEST_SOURCE) && observe("True", TEST_SOURCE) &&
             observe("true()", TEST_SOURCE) && observe("true", TEST_EXPRESSION) &&
             observe("false", TEST_EXPRESSION));
}
