#include "control.h"
#include "newlang/parser.h"
#include "newlang/semantic.h"
#include <stdio.h>

int main(int argc, char **argv)
{
    if (argc != 2) return 2;
    NLSource *source = NULL;
    NLParser *parser = NULL;
    NLSyntaxTree *tree = NULL;
    NLSemanticContext *context = NULL;
    NLCheckedFragment *artifact = NULL;
    NLCheckDiagnostic diagnostic = {0};
    if (nl_source_load(argv[1], &source) != NL_SOURCE_OK ||
        nl_parser_create(source, &parser) != NL_PARSE_OK ||
        nl_parser_parse_source_fragment(parser, &tree, NULL) != NL_PARSE_OK ||
        nl_semantic_create(&context) != NL_CHECK_OK)
        return 2;
    NLTypeId usize = nl_semantic_core_type(context, NL_TYPE_USIZE);
    NLSymbolId unproved;
    if (nl_semantic_seed_scalar(context, "unproved",
                                (NLScalarValue){usize, false, 0},
                                &unproved) != NL_CHECK_OK)
        return 2;
    NLCheckStatus status =
        nl_semantic_check_source_fragment(context, tree, &artifact, &diagnostic);
    printf("CHECK=%d diagnostic=%s", status,
           diagnostic.diagnostic.code ? diagnostic.diagnostic.code : "-");
    if (status == NL_CHECK_OK) {
        NLScalarLoopView loop = {0};
        const bool owned =
            nl_control_scalar_loop(artifact, nl_checked_root(artifact), &loop);
        printf(" owned=%d", owned);
        if (owned) {
            NLCheckStatus replay = nl_control_scalar_loop_lower(&loop);
            printf(" replay=%d slot=%zu lower=%zu", replay, loop.lower.slot,
                   loop.lower.minimum);
        }
    }
    puts("");
    nl_checked_destroy(artifact);
    nl_syntax_tree_destroy(tree);
    nl_parser_destroy(parser);
    nl_source_destroy(source);
    nl_semantic_destroy(context);
    return 0;
}
