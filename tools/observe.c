#include "h_origin_internal.h"
#include "tests/support/node_checked.h"
#include <stdlib.h>

static const NLCheckedFragment *visited[4096];
static size_t seen_count, call_count, pair_count, failed_pairs;
typedef struct {
    const NLCheckedFragment *owner, *arm;
    NLCheckedNodeId site;
    size_t index;
    NLCheckedResult result;
} Edge;
static Edge anchor;


static bool seen(const NLCheckedFragment *f)
{
    for (size_t i = 0; i < seen_count; ++i)
        if (visited[i] == f)
            return true;
    if (seen_count == 4096)
        return true;
    visited[seen_count++] = f;
    return false;
}

static void package(const NLSemanticContext *c, NLValueId value)
{
    NLSemanticValueView v;
    if (!nl_semantic_value_view(c, value, &v))
        return;
    printf(" package=%zu type=%zu carrier=%u fields=%zu", value, v.type,
           (unsigned)v.carrier, v.field_count);
    for (size_t i = 0; i < v.field_count; ++i) {
        NLSemanticValueView member;
        if (!nl_semantic_value_view(c, v.fields[i], &member))
            continue;
        if (member.allocation_region)
            printf(" allocation=%zu backing=%zu", v.fields[i], member.allocation_region);
        if (member.occupancy.region)
            printf(" storage=%zu region=%zu start=%zu length=%zu", v.fields[i],
                   member.occupancy.region, member.occupancy.start, member.occupancy.length);
        if (member.domain)
            printf(" authority=%zu domain=%zu", v.fields[i], member.domain);
        if (member.reference.place)
            printf(" pointer=%zu root=%zu incarnation=%zu", v.fields[i],
                   member.reference.place, member.reference.incarnation);
    }
    for (size_t r=1;r<=c->region_count;++r) {
        NLSemanticBackingView b;
        if (nl_semantic_backing_view(c,r,&b))
            printf(" backing%zu_live=%u",r,(unsigned)b.live);
    }
}

static void walk(const NLCheckedFragment *f, const char *path, unsigned depth)
{
    if (!f || depth > 60 || seen(f))
        return;
    const NLSemanticContext *c = nl_checked_context(f);
    for (NLCheckedNodeId id = 1; id <= nl_checked_node_count(f); ++id) {
        const NLCheckedNodeView *n = nl_checked_node_view(f, id);
        char next[2048];
        if (n->kind == NL_CHECKED_REGISTERED_CALL) {
            const NLCheckedFragment *body = nl_checked_call_body(f, id);
            const char *name = n->function && n->function <= c->function_count
                                   ? c->functions[n->function - 1].name : "?";
            printf("PUBLISHED-CALL path=%s name=%s body=%u\n", path, name, (unsigned)(body != NULL));
            if (body && (!strcmp(name, "forward") || !strcmp(name, "relay"))) {
                const NLCheckedNodeView *a = nl_checked_node_view(f, n->first_argument);
                NLSemanticBindingView formal = {0};
                NLSymbolId position = nl_h_custody_exact_formals(f, id);
                bool has_formal = position &&
                    nl_semantic_binding_view(nl_checked_context(body), position, &formal);
                bool matching = a && a->result_count == 1 && n->result_count == 1 &&
                    has_formal && a->results[0].value == formal.value &&
                    formal.value == n->results[0].value;
                printf("CALL path=%s node=%zu name=%s actual=%zu formal=%zu formal_value=%zu result=%zu same_value=%u sealed=%u world=%u\n",
                    path,id,name,a && a->result_count ? a->results[0].value : 0,
                    position,formal.value,n->result_count ? n->results[0].value : 0,
                    (unsigned)matching,(unsigned)nl_h_custody_result_valid(f,id),
                    (unsigned)nl_h_custody_result_world_present(f,id));
                printf("CALL-HISTORY canonical_body=%u same_world=%u\n",
                    (unsigned)(nl_h_custody_observe_body(f,id)==body),
                    (unsigned)(c==nl_checked_context(body)));
                if (n->result_count) {
                    printf("CALL-RESULT path=%s node=%zu",path,id);
                    package(c,n->results[0].value);
                    puts("");
                }
                failed_pairs += !matching || nl_h_custody_observe_body(f,id)!=body;
                ++call_count;
            }
            if (body) {
                snprintf(next,sizeof(next),"%s/c%zu-%s",path,id,name);
                walk(body,next,depth+1);
            }
        }
        if (n->kind == NL_CHECKED_IF) {
            const NLCheckedFragment *arms[2] = {
                nl_checked_if_arm(f,id,0), nl_checked_if_arm(f,id,1)};
            for (size_t i = 0; i < 2; ++i) {
                if (!arms[i])
                    continue;
                const NLCheckedNodeView *e = nl_checked_node_view(arms[i],nl_checked_root(arms[i]));
                if (e && e->result_count == 1 && !e->terminates) {
                    const NLCheckedFragment *other = arms[1-i];
                    const NLCheckedNodeView *oe = other ?
                        nl_checked_node_view(other,nl_checked_root(other)) : NULL;
                    bool valid = nl_h_custody_normal_if_edge(f,id,i,arms[i],
                                    nl_checked_context(arms[i]),e->results[0]);
                    bool crossed = oe && oe->result_count == 1 &&
                        nl_h_custody_normal_if_edge(f,id,i,other,
                            nl_checked_context(other),oe->results[0]);
                    printf("EDGE path=%s node=%zu arm=%zu self=%u crossed=%u numeric_result_equal=%u",
                        path,id,i,(unsigned)valid,(unsigned)crossed,
                        (unsigned)(oe && oe->result_count && e->results[0].value == oe->results[0].value));
                    package(nl_checked_context(arms[i]),e->results[0].value);
                    puts("");
                    if (!anchor.owner)
                        anchor=(Edge){f,arms[i],id,i,e->results[0]};
                    ++pair_count;
                    failed_pairs += !valid || crossed;
                } else if (e && e->terminates) {
                    size_t count = 0;
                    bool projected = nl_h_custody_arm_exit_projection(f,id,i,arms[i],&count);
                    printf("RETURN-EDGE path=%s node=%zu arm=%zu projection=%u first_exit=%zu",
                        path,id,i,(unsigned)projected,count);
                    package(nl_checked_context(arms[i]),e->returned.value);
                    puts("");
                }
                snprintf(next,sizeof(next),"%s/i%zu-%zu",path,id,i);
                walk(arms[i],next,depth+1);
            }
        }
        if (n->kind == NL_CHECKED_MATCH) {
            for (size_t i=0;i<n->item_count;++i) {
                const NLCheckedFragment *arm=nl_checked_match_arm(f,id,i);
                const NLCheckedNodeView *node = arm ? nl_checked_node_view(arm,nl_checked_root(arm)) : NULL;
                printf("PUBLISHED-ARM path=%s match=%zu index=%zu known=%zu retained=%u arm_variant=%zu\n",
                       path,id,i,n->variant,(unsigned)(arm != NULL),node ? node->variant : 0);
                snprintf(next,sizeof(next),"%s/m%zu-%zu",path,id,i);
                walk(arm,next,depth+1);
            }
        }
        if (n->kind == NL_CHECKED_LOAN_HEADER) {
            printf("LOAN path=%s node=%zu source=%zu place=%zu scope=%zu nonescape=%u\n",
                path,id,n->loan.source,n->loan.place,n->loan.scope,
                (unsigned)n->loan.body_nonescape_proved);
        }
        if (n->kind == NL_CHECKED_INITIALIZE || n->kind == NL_CHECKED_DESTROY) {
            printf("LIFETIME path=%s node=%zu kind=%u root=%zu incarnation=%zu domain=%zu backing=%zu\n",
                path,id,(unsigned)n->kind,n->lifetime_place,n->lifetime_incarnation,
                n->lifetime_domain,n->lifetime_range.region);
        }
        if (n->kind == NL_CHECKED_BINDING && n->symbol &&
            n->symbol <= c->binding_count) {
            const char *name=c->bindings[n->symbol-1].name;
            if (name && (!strcmp(name,"donor") || !strcmp(name,"receiver"))) {
                const NLSemanticBindingView b=c->bindings[n->symbol-1].view;
                printf("BIND path=%s node=%zu name=%s symbol=%zu place=%zu availability=%u",
                    path,id,name,n->symbol,b.place,(unsigned)b.availability);
                package(c,b.value);
                puts("");
            }
        }
    }
    const NLCheckedFragment *alternate=nl_h_owner_alternate(f);
    if (alternate) {
        char next[2048];
        snprintf(next,sizeof(next),"%s/alternate",path);
        walk(alternate,next,depth+1);
    }
}

static bool examine(const char *path)
{
    NLSource *source=NULL;
    NLParser *parser=NULL;
    NLSyntaxTree *unit=NULL;
    NLSemanticContext *context=NULL;
    CHECK(nl_source_load(path,&source)==NL_SOURCE_OK &&
          nl_parser_create(source,&parser)==NL_PARSE_OK &&
          nl_parser_parse_function_unit(parser,&unit,NULL)==NL_PARSE_OK &&
          nl_semantic_create(&context)==NL_CHECK_OK);
    TestState *before=calloc(1,sizeof(*before));
    CHECK(before && test_state(context,before));
    const NLSyntaxTree *units[]={unit};
    NLFunctionUnitDiagnostic diagnostic={0};
    NLCheckStatus status=nl_semantic_register_function_unit(context,units,1,&diagnostic);
    if (status!=NL_CHECK_OK) {
        bool unchanged=test_unchanged(context,before);
        printf("REJECT phase=registration status=%u code=%s span=%zu-%zu rollback=%u artifact=NULL\n",
            (unsigned)status,diagnostic.diagnostic.diagnostic.code,
            diagnostic.diagnostic.span.start_byte,diagnostic.diagnostic.span.end_byte,(unsigned)unchanged);
        CHECK(unchanged);
    } else {
        CHECK(test_state(context,before));
        NLSource *entry_source=NULL;
        NLParser *entry_parser=NULL;
        NLSyntaxTree *entry_tree=NULL;
        NLCheckedFragment *entry=NULL;
        NLCheckDiagnostic d={0};
        CHECK(nl_source_create("main()",6,"F-entry",&entry_source)==NL_SOURCE_OK &&
              nl_parser_create(entry_source,&entry_parser)==NL_PARSE_OK &&
              nl_parser_parse_expression_fragment(entry_parser,&entry_tree,NULL)==NL_PARSE_OK);
        status=nl_semantic_check_expression(context,entry_tree,&entry,&d);
        if (status!=NL_CHECK_OK) {
            bool unchanged=test_unchanged(context,before);
            printf("REJECT phase=actual-main status=%u code=%s span=%zu-%zu rollback=%u artifact_NULL=%u\n",
                (unsigned)status,d.diagnostic.code,d.span.start_byte,d.span.end_byte,
                (unsigned)unchanged,(unsigned)(entry==NULL));
            CHECK(unchanged && !entry);
        } else {
            seen_count=call_count=pair_count=failed_pairs=0;
            printf("ACCEPT source=%s origin_valid=%u custody_valid=%u\n",path,
                (unsigned)nl_h_origin_validate(entry),(unsigned)nl_h_custody_validate(entry));
            CHECK(nl_h_custody_validate(entry));
            walk(entry,"entry",0);
            printf("TOTAL fragments=%zu calls=%zu pairs=%zu failed_pairs=%zu\n",
                seen_count,call_count,pair_count,failed_pairs);
            CHECK(!failed_pairs);
        }
        nl_checked_destroy(entry);
        nl_syntax_tree_destroy(entry_tree);
        nl_parser_destroy(entry_parser);
        nl_source_destroy(entry_source);
    }
    free(before);
    nl_semantic_destroy(context);
    nl_syntax_tree_destroy(unit);
    nl_parser_destroy(parser);
    nl_source_destroy(source);
    return true;
}
static bool compare_independent(const char *path)
{
    TestNode a={0}, b={0};
    CHECK(node_checked_load(path,&a) && node_checked_load(path,&b));
    seen_count=call_count=pair_count=failed_pairs=0;
    anchor=(Edge){0};
    walk(a.entry,"independent-A",0);
    Edge left=anchor;
    seen_count=call_count=pair_count=failed_pairs=0;
    anchor=(Edge){0};
    walk(b.entry,"independent-B",0);
    Edge right=anchor;
    CHECK(left.owner && right.owner);
    bool same_numeric=left.result.value==right.result.value &&
        left.result.type==right.result.type;
    bool crossed=nl_h_custody_normal_if_edge(left.owner,left.site,left.index,
        right.arm,nl_checked_context(right.arm),right.result);
    printf("INDEPENDENT-CROSS same_numeric=%u crossed=%u\n",
        (unsigned)same_numeric,(unsigned)crossed);
    CHECK(same_numeric && !crossed);
    node_checked_destroy(&a);
    node_checked_destroy(&b);
    return true;
}
int main(int argc,char **argv)
{
    if(argc==3 && !strcmp(argv[1],"--independent"))
        return compare_independent(argv[2]) ? 0 : 1;
    if(argc!=2)
        return 2;
    return examine(argv[1]) ? 0 : 1;
}
