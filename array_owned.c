#include <stdio.h>
#include <stdlib.h>

#include "newlang/array4.h"
#include "newlang/parser.h"
#include "newlang/semantic.h"
#include "newlang/source.h"

int main(int argc, char **argv)
{
    NLSource *source = NULL;
    NLSource *call_source = NULL;
    NLParser *parser = NULL;
    NLParser *call_parser = NULL;
    NLSyntaxTree *unit = NULL;
    NLSyntaxTree *call = NULL;
    NLSemanticContext *context = NULL;
    NLCheckedFragment *entry = NULL;
    const NLSyntaxTree *units[] = { NULL };
    int result = EXIT_FAILURE;

    if (argc != 2 || nl_source_load(argv[1], &source) != NL_SOURCE_OK ||
        nl_parser_create(source, &parser) != NL_PARSE_OK ||
        nl_parser_parse_function_unit(parser, &unit, NULL) != NL_PARSE_OK ||
        nl_semantic_create(&context) != NL_CHECK_OK) {
        fputs("source preparation failed\n", stderr);
        goto cleanup;
    }
    units[0] = unit;
    if (nl_semantic_register_function_unit(context, units, 1, NULL) != NL_CHECK_OK ||
        nl_source_create("main()", 6, "<v-entry>", &call_source) != NL_SOURCE_OK ||
        nl_parser_create(call_source, &call_parser) != NL_PARSE_OK ||
        nl_parser_parse_expression_fragment(call_parser, &call, NULL) != NL_PARSE_OK ||
        nl_semantic_check_expression(context, call, &entry, NULL) != NL_CHECK_OK) {
        fputs("registered entry preparation failed\n", stderr);
        goto cleanup;
    }

    nl_syntax_tree_destroy(unit);
    unit = NULL;
    nl_syntax_tree_destroy(call);
    call = NULL;
    const NLCheckedFragment *body = nl_checked_call_body(entry, nl_checked_root(entry));
    NLArray4Construction actual;
    const size_t count = nl_checked_array4_count(body);
    const bool authentic = count == 1 && nl_checked_array4_view_at(body, 0, &actual) &&
                           nl_checked_array4_valid_at(body, 0, &actual);
    if (!authentic) {
        fputs("authentic Array construction validation failed\n", stderr);
        goto cleanup;
    }
    NLArray4Construction swapped = actual;
    swapped.elements[0].place = actual.elements[1].place;
    const bool rejected = !nl_checked_array4_valid_at(body, 0, &swapped);
    printf("originals %zu authentic %u wrong_child_rejected %u\n",
           count, (unsigned)authentic, (unsigned)rejected);
    result = rejected ? EXIT_SUCCESS : EXIT_FAILURE;

cleanup:
    nl_checked_destroy(entry);
    nl_syntax_tree_destroy(call);
    nl_syntax_tree_destroy(unit);
    nl_parser_destroy(call_parser);
    nl_parser_destroy(parser);
    nl_semantic_destroy(context);
    nl_source_destroy(call_source);
    nl_source_destroy(source);
    return result;
}
