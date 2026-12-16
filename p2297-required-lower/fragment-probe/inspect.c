#include "control.h"
#include "semantic_check.h"
#include <stdlib.h>

static bool inspect(const char *path, const char *expected,
                    size_t type_kind, size_t bound)
{
    NLSource *source = NULL;
    NLParser *parser = NULL;
    NLSyntaxTree *tree = NULL;
    NLSemanticContext *context = NULL;
    NLCheckedFragment *fragment = NULL;
    CHECK(nl_source_load(path, &source) == NL_SOURCE_OK);
    CHECK(nl_parser_create(source, &parser) == NL_PARSE_OK);
    CHECK(nl_parser_parse_source_fragment(parser, &tree, NULL) == NL_PARSE_OK);
    CHECK(nl_semantic_create(&context) == NL_CHECK_OK);
    NLSymbolId original;
    CHECK(nl_semantic_seed_scalar(
              context, "unrelated",
              (NLScalarValue){nl_semantic_core_type(context, NL_TYPE_USIZE),
                              true, 42},
              &original) == NL_CHECK_OK);
    TestState before;
    CHECK(test_state(context, &before));
    NLCheckDiagnostic diagnostic = {0};
    const NLCheckStatus status =
        nl_semantic_check_source_fragment(context, tree, &fragment, &diagnostic);
    if (expected) {
        CHECK(status == NL_CHECK_ANALYSIS_PRECISION_LIMIT &&
              diagnostic.diagnostic.code &&
              strcmp(expected, diagnostic.diagnostic.code) == 0 && !fragment &&
              test_unchanged(context, &before));
        printf("CHECK refused: %s, owner and context preserved\n", expected);
    } else {
        CHECK(status == NL_CHECK_OK && fragment &&
              nl_checked_context(fragment) == context &&
              nl_checked_source(fragment) == source && !diagnostic.diagnostic.code);
        const NLCheckedNodeId root = nl_checked_root(fragment);
        const NLCheckedNodeView *node = nl_checked_node_view(fragment, root);
        NLSemanticTypeView type;
        NLScalarLoopView loop = {0};
        CHECK(node && nl_semantic_type_view(context, node->type, &type) &&
              (size_t)type.kind == type_kind &&
              nl_control_scalar_loop(fragment, root, &loop) &&
              nl_control_scalar_loop_lower(&loop) == NL_CHECK_OK &&
              loop.lower.slot == 0 && loop.lower.minimum == bound);
        printf("CHECK owned: slot=%zu bound=%zu continue=%zu break=%zu\n",
               loop.lower.slot, loop.lower.minimum,
               (size_t)node->continue_edges, (size_t)node->break_edges);
    }
    nl_checked_destroy(fragment);
    nl_semantic_destroy(context);
    nl_syntax_tree_destroy(tree);
    nl_parser_destroy(parser);
    nl_source_destroy(source);
    return true;
}

int main(int argc, char **argv)
{
    if (argc == 4) {
        const size_t type_kind = strcmp(argv[2], "bool") == 0 ? NL_TYPE_BOOL : NL_TYPE_USIZE;
        return inspect(argv[1], NULL, type_kind, (size_t)strtoull(argv[3], NULL, 10)) ? 0 : 1;
    }
    return argc == 3 && inspect(argv[1], argv[2], 0, 0) ? 0 : 1;
}
