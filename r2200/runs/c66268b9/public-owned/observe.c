#include "newlang/checked_c_node.h"
#include "newlang/parser.h"

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

enum { max_fragments = 256 };

struct observation {
    const NLSource *source;
    const NLCheckedFragment *visited[max_fragments];
    size_t count;
};

static int same_source(const NLSource *left, const NLSource *right)
{
    NLSourceView l, r;
    size_t length = nl_source_length(right);
    const NLSourceSpan all = {0, length};
    return left != NULL && nl_source_length(left) == length &&
           nl_source_view(left, all, &l) && nl_source_view(right, all, &r) &&
           memcmp(l.bytes, r.bytes, length) == 0;
}

static int owned_trace(struct observation *obs, const NLCheckedFragment *part,
                       int relation, size_t depth)
{
    if (part == NULL)
        return 0;
    for (size_t index = 0; index < obs->count; ++index)
        if (obs->visited[index] == part)
            return 0;
    if (obs->count == max_fragments || depth > 24)
        return 1;
    size_t index = ++obs->count;
    obs->visited[index - 1] = part;
    const NLSemanticContext *world = nl_checked_context(part);
    const NLSource *definition = nl_checked_source(part);
    size_t count = nl_checked_node_count(part);
    if (world == NULL || definition == NULL || count == 0)
        return 1;
    printf("artifact %zu depth=%zu relation=%d owns-source-bytes=%d nodes=%zu\n",
           index, depth, relation, same_source(definition, obs->source), count);
    for (NLCheckedNodeId id = 1; id <= count; ++id) {
        const NLCheckedNodeView *view = nl_checked_node_view(part, id);
        if (view == NULL || !nl_source_span_valid(definition, view->span))
            return 1;
        if (view->kind == NL_CHECKED_RETURN) {
            printf("RETURN %zu span=%zu:%zu terminates=%d returned=%d\n",
                   index, view->span.start_byte, view->span.end_byte,
                   view->terminates, view->returned.type != 0);
        } else if (view->kind == NL_CHECKED_TRY_ALLOCATE_ONE) {
            printf("TRIAL %zu span=%zu:%zu issued=%d success=%d len=%zu\n",
                   index, view->span.start_byte, view->span.end_byte,
                   view->allocation_trial, view->allocation_success,
                   view->allocation_size);
        } else if (view->kind == NL_CHECKED_DEALLOCATE) {
            const NLCheckedNodeView *allocation =
                nl_checked_node_view(part, view->first_argument);
            const NLCheckedNodeView *raw = allocation == NULL ? NULL :
                nl_checked_node_view(part, allocation->next_argument);
            NLSemanticValueView authority, claim;
            if (allocation != NULL && raw != NULL &&
                allocation->result_count == 1 && raw->result_count == 1 &&
                nl_semantic_value_view(world, allocation->results[0].value, &authority) &&
                nl_semantic_value_view(world, raw->results[0].value, &claim)) {
                printf("RELEASE %zu span=%zu:%zu matched-view=%d\n",
                       index, view->span.start_byte, view->span.end_byte,
                       authority.allocation_region != 0 &&
                       authority.allocation_region == claim.occupancy.region);
            }
        }
        if (view->kind == NL_CHECKED_IF || view->kind == NL_CHECKED_MATCH) {
            for (size_t arm = 0; arm < 2; ++arm) {
                const NLCheckedFragment *child = view->kind == NL_CHECKED_IF ?
                    nl_checked_if_arm(part, id, arm) :
                    nl_checked_match_arm(part, id, arm);
                if (view->kind == NL_CHECKED_IF) {
                    printf("IF %zu span=%zu:%zu normal=%zu returns=%zu terminal=%d results=%zu arm=%zu qualified=%d\n",
                           index, view->span.start_byte, view->span.end_byte,
                           view->normal_arms, view->return_edges, view->terminates,
                           view->result_count, arm, child != NULL &&
                               nl_checked_context(child) != world);
                }
                if (owned_trace(obs, child,
                                view->kind == NL_CHECKED_IF ? 2 : 1, depth + 1))
                    return 1;
            }
        }
        if (view->kind == NL_CHECKED_REGISTERED_CALL && view->body_backed) {
            const NLCheckedFragment *body = nl_checked_call_body(part, id);
            if (view->producer.entry_proved || view->producer.return_proved)
                printf("PRODUCER %zu validated=%d\n", index,
                       nl_checked_producer_valid(part, id));
            if (owned_trace(obs, body, 3, depth + 1))
                return 1;
        }
    }
    return 0;
}

#define REQUIRE(condition, message) \
    do { if (!(condition)) { fprintf(stderr, "%s\n", (message)); goto cleanup; } } while (0)

int main(int argc, char **argv)
{
    if (argc != 3)
        return 2;
    int status = 1;
    const char entry[] = "main()";
    NLSource *source = NULL, *call = NULL, *ordinary = NULL;
    NLParser *parser = NULL, *call_parser = NULL;
    NLSyntaxTree *tree = NULL, *call_tree = NULL;
    NLSemanticContext *context = NULL;
    NLCheckedFragment *owned = NULL;
    NLSourceView expected;
    char *generated = NULL;
    size_t size = 0;

    REQUIRE(nl_source_load(argv[1], &source) == NL_SOURCE_OK, "source load");
    REQUIRE(nl_parser_create(source, &parser) == NL_PARSE_OK, "unit parser");
    REQUIRE(nl_parser_parse_function_unit(parser, &tree, NULL) == NL_PARSE_OK,
            "unit parse");
    REQUIRE(nl_semantic_create(&context) == NL_CHECK_OK, "semantic context");
    const NLSyntaxTree *const units[] = {tree};
    REQUIRE(nl_semantic_register_function_unit(context, units, 1, NULL) == NL_CHECK_OK,
            "public function-unit registration");
    REQUIRE(nl_source_create(entry, sizeof entry - 1, "ordinary entry", &call) ==
                NL_SOURCE_OK, "ordinary entry source");
    REQUIRE(nl_parser_create(call, &call_parser) == NL_PARSE_OK,
            "entry parser");
    REQUIRE(nl_parser_parse_expression_fragment(call_parser, &call_tree, NULL) ==
                NL_PARSE_OK, "entry parse");
    REQUIRE(nl_semantic_check_expression(context, call_tree, &owned, NULL) == NL_CHECK_OK,
            "public source-issued entry check");
    REQUIRE(nl_checked_c_node(owned, &generated, &size) == NL_NODE_C_OK,
            "owned-to-C17 public validator/lowering");
    REQUIRE(nl_source_load(argv[2], &ordinary) == NL_SOURCE_OK, "ordinary C readback");
    const NLSourceSpan full = {0, nl_source_length(ordinary)};
    REQUIRE(nl_source_view(ordinary, full, &expected), "ordinary C bytes");
    REQUIRE(expected.length == size && memcmp(expected.bytes, generated, size) == 0,
            "public owned C differs from normal CLI exact bytes");
    printf("same ordinary C bytes %zu\n", size);
    struct observation obs = { .source = source };
    REQUIRE(owned_trace(&obs, owned, 0, 0) == 0, "invalid public owned trace");
    printf("public fragment count %zu\n", obs.count);
    status = 0;
cleanup:
    free(generated);
    nl_checked_destroy(owned);
    nl_semantic_destroy(context);
    nl_syntax_tree_destroy(call_tree);
    nl_syntax_tree_destroy(tree);
    nl_parser_destroy(call_parser);
    nl_parser_destroy(parser);
    nl_source_destroy(ordinary);
    nl_source_destroy(call);
    nl_source_destroy(source);
    return status;
}
