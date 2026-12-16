#include "semantic_check.h"

#include <stdio.h>

static bool probe(const char *fixture, bool expect_pass)
{
    char bytes[256];
    FILE *file = fopen(fixture, "rb");
    CHECK(file != NULL);
    const size_t length = fread(bytes, 1, sizeof(bytes), file);
    CHECK(!ferror(file) && feof(file));
    CHECK(fclose(file) == 0);

    NLSource *source = NULL;
    NLParser *parser = NULL;
    NLSyntaxTree *tree = NULL;
    NLSemanticContext *context = NULL;
    NLCheckedFragment *fragment = NULL;
    NLCheckDiagnostic diagnostic = {0};
    TestState before;

    CHECK(nl_source_create(bytes, length, "source-fragment.pank", &source) ==
          NL_SOURCE_OK);
    CHECK(nl_parser_create(source, &parser) == NL_PARSE_OK);
    const NLParseStatus parsed =
        nl_parser_parse_source_fragment(parser, &tree, NULL);
    printf("parse=%d bytes=%zu\n", (int)parsed, length);
    CHECK(parsed == NL_PARSE_OK);
    CHECK(nl_semantic_create(&context) == NL_CHECK_OK);
    CHECK(test_state(context, &before));
    printf("prelude_functions=%zu\n", before.counts.functions);

    const NLCheckStatus status =
        nl_semantic_check_source_fragment(context, tree, &fragment, &diagnostic);
    printf("check=%d artifact=%s\n", (int)status, fragment == NULL ? "null" : "owned");

    if (status == NL_CHECK_OK) {
        CHECK(fragment != NULL);
        const NLCheckedNodeView *block =
            nl_checked_node_view(fragment, nl_checked_root(fragment));
        CHECK(block && block->kind == NL_CHECKED_BLOCK && block->result_count == 1);
        CHECK(block->results[0].type == nl_semantic_core_type(context, NL_TYPE_U8));
        const NLCheckedNodeView *tail = nl_checked_node_view(fragment, block->tail);
        CHECK(tail && tail->kind == NL_CHECKED_NUMERIC_CONVERSION);
        const NLCheckedNodeView *operand =
            nl_checked_node_view(fragment, tail->first_argument);
        CHECK(operand && operand->result_count == 1 &&
              operand->results[0].type == nl_semantic_core_type(context, NL_TYPE_USIZE));
        NLSemanticValueView value = {0};
        CHECK(nl_semantic_value_view(context, operand->results[0].value, &value));
        CHECK(value.scalar_known && value.scalar_value == 42);
        printf("result=u8 input=usize(42)\n");
    } else {
        CHECK(nl_check_diagnostic_render(stderr, source, &diagnostic));
        CHECK(status == NL_CHECK_SEMANTIC_ERROR && fragment == NULL);
        CHECK(strcmp(diagnostic.diagnostic.code, "P3-UNKNOWN-CALLEE") == 0);
        CHECK(test_unchanged(context, &before));
        printf("diagnostic=%s begin=%zu end=%zu rollback=unchanged\n",
               diagnostic.diagnostic.code, diagnostic.span.start_byte,
               diagnostic.span.end_byte);
    }

    nl_checked_destroy(fragment);
    nl_syntax_tree_destroy(tree);
    nl_parser_destroy(parser);
    nl_source_destroy(source);
    nl_semantic_destroy(context);
    return (status == NL_CHECK_OK) == expect_pass;
}

int main(int argc, char **argv)
{
    if (argc != 3 ||
        (strcmp(argv[2], "accept") && strcmp(argv[2], "reject")))
        return 2;
    return probe(argv[1], strcmp(argv[2], "accept") == 0) ? 0 : 1;
}
