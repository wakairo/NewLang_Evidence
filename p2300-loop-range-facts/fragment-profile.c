#include "control.h"
#include "semantic_check.h"

static bool inspect(const char *path)
{
    NLSource *source = NULL;
    NLParser *parser = NULL;
    NLSyntaxTree *syntax = NULL;
    NLSemanticContext *context = NULL;
    NLCheckedFragment *artifact = NULL;
    CHECK(nl_source_load(path, &source) == NL_SOURCE_OK);
    CHECK(nl_parser_create(source, &parser) == NL_PARSE_OK);
    CHECK(nl_parser_parse_source_fragment(parser, &syntax, NULL) == NL_PARSE_OK);
    CHECK(nl_semantic_create(&context) == NL_CHECK_OK);
    NLSymbolId original;
    const NLTypeId usize = nl_semantic_core_type(context, NL_TYPE_USIZE);
    CHECK(nl_semantic_seed_scalar(context, "original",
                                  (NLScalarValue){usize, true, 76}, &original) ==
          NL_CHECK_OK);
    TestState before;
    CHECK(test_state(context, &before));

    NLCheckDiagnostic diagnostic = {0};
    const NLCheckStatus status = nl_semantic_check_source_fragment(
        context, syntax, &artifact, &diagnostic);
    if (status == NL_CHECK_OK) {
        CHECK(artifact && nl_checked_context(artifact) == context &&
              nl_checked_source(artifact) == source);
        NLScalarLoopView loop = {0};
        CHECK(nl_control_scalar_loop(artifact, nl_checked_root(artifact), &loop) &&
              nl_control_scalar_loop_lower(&loop) == NL_CHECK_OK);
        printf("CHECK owned slot=%zu minimum=%zu\n", loop.lower.slot,
               loop.lower.minimum);
    } else {
        CHECK(status == NL_CHECK_ANALYSIS_PRECISION_LIMIT && !artifact &&
              diagnostic.diagnostic.code && test_unchanged(context, &before));
        printf("CHECK refused %s, context and owner preserved\n",
               diagnostic.diagnostic.code);
    }
    nl_checked_destroy(artifact);
    nl_semantic_destroy(context);
    nl_syntax_tree_destroy(syntax);
    nl_parser_destroy(parser);
    nl_source_destroy(source);
    return true;
}

int main(int argc, char **argv)
{
    if (argc != 2)
        return 2;
    return inspect(argv[1]) ? 0 : 1;
}
