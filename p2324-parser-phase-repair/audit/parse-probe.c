#include "newlang/parser.h"
#include "newlang/semantic.h"
#include <stdio.h>
#include <string.h>

int main(int argc, char **argv)
{
    NLSource *source = NULL;
    NLParser *parser = NULL;
    NLSyntaxTree *tree = NULL;
    NLSemanticContext *context = NULL;
    if (argc != 3 || nl_source_load(argv[2], &source) != NL_SOURCE_OK ||
        nl_parser_create(source, &parser) != NL_PARSE_OK)
        return 2;
    NLParseDiagnostic syntax = {0};
    const bool fragment = strcmp(argv[1], "fragment") == 0;
    const NLParseStatus parsed =
        fragment ? nl_parser_parse_source_fragment(parser, &tree, &syntax)
                 : nl_parser_parse_function_unit(parser, &tree, &syntax);
    printf("SOURCE %d %s %zu:%zu\n", parsed,
           syntax.diagnostic.code ? syntax.diagnostic.code : "-",
           syntax.span.start_byte, syntax.span.end_byte);
    if (parsed == NL_PARSE_OK && !fragment) {
        NLFunctionUnitDiagnostic diagnostic = {0};
        const NLSyntaxTree *inputs[] = {tree};
        if (nl_semantic_create(&context) != NL_CHECK_OK)
            return 2;
        const NLCheckStatus status =
            nl_semantic_register_function_unit(context, inputs, 1, &diagnostic);
        printf("REGISTER %d %s\n", status, diagnostic.diagnostic.diagnostic.code
                                      ? diagnostic.diagnostic.diagnostic.code
                                      : "-");
    }
    nl_semantic_destroy(context);
    nl_syntax_tree_destroy(tree);
    nl_parser_destroy(parser);
    nl_source_destroy(source);
    return 0;
}
