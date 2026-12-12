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


static size_t source_offset(const NLSource *definition, const NLSource *source)
{
    NLSourceView part, full;
    const NLSourceSpan p = {0, nl_source_length(definition)};
    const NLSourceSpan f = {0, nl_source_length(source)};
    if (!nl_source_view(definition, p, &part) || !nl_source_view(source, f, &full) ||
        part.length == 0 || part.length > full.length)
        return 0;
    for (size_t start = 0; start <= full.length - part.length; ++start)
        if (memcmp(full.bytes + start, part.bytes, part.length) == 0)
            return start + 1;
    return 0;
}

static int span_text(const NLSource *source, NLSourceSpan span, const char *target)
{
    NLSourceView view;
    const size_t length = strlen(target);
    return nl_source_view(source, span, &view) && view.length == length &&
           memcmp(view.bytes, target, length) == 0;
}

static void trace_package(const NLSemanticContext *world, const char *role,
                          NLCheckedResult result)
{
    NLSemanticValueView value, allocation, raw;
    if (result.type == 0 || result.value == 0 ||
        !nl_semantic_value_view(world, result.value, &value)) {
        printf("PACKAGE %s visible=0\n", role);
        return;
    }
    printf("PACKAGE %s visible=1 fields=%zu", role, value.field_count);
    if (value.field_count == 2 &&
        nl_semantic_value_view(world, value.fields[0], &allocation) &&
        nl_semantic_value_view(world, value.fields[1], &raw)) {
        printf(" raw-pair=%d range=%zu:%zu",
               allocation.allocation_region != 0 &&
               allocation.allocation_region == raw.occupancy.region,
               raw.occupancy.start, raw.occupancy.length);
    } else if (value.field_count == 3 &&
        nl_semantic_value_view(world, value.fields[0], &raw) &&
        nl_semantic_value_view(world, value.fields[1], &allocation)) {
        NLSemanticValueView domain;
        NLSemanticPlaceView place;
        if (nl_semantic_value_view(world, value.fields[2], &domain) &&
            nl_semantic_place_view(world, raw.reference.place, &place)) {
            printf(" live-tail-fields=%d",
                   allocation.allocation_region != 0 &&
                   place.placement.region == allocation.allocation_region &&
                   place.governing_domain == domain.domain &&
                   place.incarnation == raw.reference.incarnation);
        }
    }
    putchar('\n');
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
    printf("SOURCE-PLAN %zu original-slice-offset-plus-one=%zu\n",
           index, source_offset(definition, obs->source));
    for (NLCheckedNodeId id = 1; id <= count; ++id) {
        const NLCheckedNodeView *view = nl_checked_node_view(part, id);
        if (view == NULL || !nl_source_span_valid(definition, view->span))
            return 1;
        if (view->kind == NL_CHECKED_BINDING &&
            span_text(definition, view->name, "spare_measure")) {
            const NLCheckedNodeView *origin = nl_checked_node_view(part, view->initializer);
            NLSemanticTypeView scalar_type;
            int proven = origin != NULL && origin->kind == NL_CHECKED_U8_LITERAL &&
                origin->has_scalar_result && origin->scalar_result.known &&
                origin->scalar_result.value == 173 &&
                nl_semantic_type_view(world, origin->scalar_result.type, &scalar_type) &&
                scalar_type.is_copy;
            printf("INDEPENDENT-COPY %zu scalar-173=%d\n", index, proven);
        }
        if (view->kind == NL_CHECKED_BINDING &&
            (span_text(definition, view->name, "returned_original") ||
             span_text(definition, view->name, "incoming_tail"))) {
            const NLCheckedNodeView *origin = nl_checked_node_view(part, view->initializer);
            NLSemanticBindingView binding;
            int state = nl_semantic_binding_view(world, view->symbol, &binding) ?
                (int)binding.availability : -1;
            printf("FRESH-REBIND %zu operand-consumed=%d distinct-symbol=%d final-availability=%d\n",
                   index, origin != NULL && origin->value_use == NL_VALUE_CONSUMED,
                   origin != NULL && view->symbol != origin->symbol, state);
        }
        if (view->kind == NL_CHECKED_RETURN) {
            trace_package(world, "return", view->returned);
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
                    if (arm == 0) {
                        const NLCheckedFragment *other = nl_checked_if_arm(part, id, 1);
                        printf("WORLDS-DISTINCT %d\n",
                               child != NULL && other != NULL && child != other &&
                               nl_checked_context(child) != nl_checked_context(other));
                    }
                    if (arm == 0 && view->result_count == 1)
                        trace_package(world, "visible-if-result", view->results[0]);
                    if (child != NULL) {
                        const NLCheckedNodeView *edge =
                            nl_checked_node_view(child, nl_checked_root(child));
                        if (edge != NULL) {
                            printf("EDGE %zu arm=%zu terminal=%d results=%zu returned=%d\n",
                                   index, arm, edge->terminates, edge->result_count,
                                   edge->returned.type != 0);
                            if (edge->result_count == 1)
                                trace_package(nl_checked_context(child), "qualified-arm-result",
                                              edge->results[0]);
                            if (edge->returned.type != 0)
                                trace_package(nl_checked_context(child), "qualified-arm-return",
                                              edge->returned);
                        }
                    }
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

            if (body != NULL) {
                printf("CALL-TARGET %zu registered-function=%zu call-result=%zu retained-body-slice=%zu selected-helper=%d\n",
                       index, view->function, view->result_count,
                       source_offset(nl_checked_source(body), obs->source),
                       span_text(definition, view->name, "select_original"));
                if (view->result_count == 1)
                    trace_package(world, "actual-call-result", view->results[0]);
            }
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
