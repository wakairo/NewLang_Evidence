#include <assert.h>
#include "node_checked.h"
#include "newlang/raw_storage.h"
#include "h_origin_internal.h"

typedef struct {
    size_t trials;
    size_t named_borrows;
    size_t payload_reads;
} Counts;

static NLSemanticValueView package(const NLSemanticContext *c, NLValueId id)
{
    NLSemanticValueView value;
    assert(nl_semantic_value_view(c, id, &value));
    return value;
}

static const NLCheckedNodeView *node_at(const NLCheckedFragment *f,
                                        NLCheckedNodeId id)
{
    const NLCheckedNodeView *node = nl_checked_node_view(f, id);
    assert(node);
    return node;
}

static void observe_release(const NLCheckedFragment *arm,
                             const NLCheckedNodeView *node)
{
    const NLSemanticContext *c = nl_checked_context(arm);
    if (node->kind == NL_CHECKED_DEALLOCATE) {
        const NLCheckedNodeView *a = node_at(arm, node->first_argument);
        const NLCheckedNodeView *s = node_at(arm, a->next_argument);
        const NLSemanticValueView allocation = package(c, a->results[0].value);
        const NLSemanticValueView storage = package(c, s->results[0].value);
        NLSemanticBackingView backing;
        assert(allocation.allocation_region == storage.occupancy.region);
        assert(nl_semantic_backing_view(c, storage.occupancy.region, &backing));
        assert(!storage.occupancy.start && storage.occupancy.length == backing.size);
        printf("  release backing=%zu full_length=%zu\n",
               storage.occupancy.region, storage.occupancy.length);
    } else if (node->kind == NL_CHECKED_INITIALIZE || node->kind == NL_CHECKED_DESTROY) {
        printf("  %s Domain=%zu place=%zu incarnation=%zu backing=%zu range=[%zu,%zu)\n",
               node->kind == NL_CHECKED_INITIALIZE ? "initialize" : "destroy",
               node->lifetime_domain, node->lifetime_place, node->lifetime_incarnation,
               node->lifetime_range.region, node->lifetime_range.start,
               node->lifetime_range.start + node->lifetime_range.length);
    } else if (node->kind == NL_CHECKED_DOMAIN_FINALIZE) {
        const NLCheckedNodeView *a = node_at(arm, node->first_argument);
        const NLSemanticValueView value = package(c, a->results[0].value);
        assert(value.domain);
        printf("  finalize Domain=%zu\n", value.domain);
    }
}

static void observe_trial(const NLCheckedFragment *entry, const NLCheckedFragment *f,
                           NLCheckedNodeId match_id, const NLCheckedNodeView *match,
                           const NLCheckedNodeView *trial)
{
    const NLSemanticContext *c = nl_checked_context(f);
    NLSemanticTypeView type;
    assert(trial->allocation_trial && !trial->result_count && match->item_count == 2);
    assert(nl_semantic_type_view(c, trial->allocation_target, &type));
    assert(type.layout_known && type.size == trial->allocation_size &&
           type.alignment == trial->allocation_alignment);
    const NLCheckedFragment *arms[2];
    assert(nl_h_origin_copy_arms(entry, f, match_id, arms));
    printf("trial=%zu byte=%zu %s match=%zu byte=%zu common_option=%zu "
           "target=%zu type_kind=%d size=%zu align=%zu\n",
           match->initializer, trial->span.start_byte, trial->symbol ? "let" : "direct",
           match_id, match->span.start_byte, trial->type, trial->allocation_target,
           type.kind, type.size, type.alignment);
    for (size_t i = 0; i < 2; ++i) {
        assert(arms[i] == nl_checked_match_arm(f, match_id, i));
        const NLCheckedNodeView *root = node_at(arms[i], nl_checked_root(arms[i]));
        const NLCheckedNodeView *grant = node_at(arms[i], root->initializer);
        const NLSemanticContext *world = nl_checked_context(arms[i]);
        assert(grant->allocation_success == (i == 1));
        assert(grant->type == trial->type && grant->allocation_target == trial->allocation_target &&
               grant->allocation_size == type.size && grant->allocation_alignment == type.alignment);
        assert(grant->result_count == 1);
        const NLSemanticValueView outcome = package(world, grant->results[0].value);
        assert(outcome.variant == i + 1 && outcome.type == trial->type);
        assert((grant->backing != 0) == (i == 1) &&
               (grant->allocation_authority != 0) == (i == 1) &&
               (grant->storage_authority != 0) == (i == 1));
        if (i) {
            NLSemanticBackingView backing;
            const NLSemanticValueView a = package(world, grant->allocation_authority);
            const NLSemanticValueView s = package(world, grant->storage_authority);
            NLSemanticBindingView bundle;
            NLSemanticTypeView bundle_type;
            assert(nl_semantic_binding_view(world, root->symbol, &bundle) &&
                   nl_semantic_type_view(world, bundle.type, &bundle_type) &&
                   bundle_type.field_count == 2);
            assert(a.allocation_region == grant->backing && s.occupancy.region == grant->backing &&
                   s.occupancy.start == 0 && s.occupancy.length == type.size);
            assert(nl_semantic_backing_view(world, grant->backing, &backing));
            assert(backing.size == type.size && backing.alignment == type.alignment);
            printf("  Some target=%zu bundle_type=%zu backing=%zu size=%zu align=%zu "
                   "allocation=%zu storage=%zu\n", grant->allocation_target, bundle.type,
                   grant->backing, backing.size, backing.alignment,
                   grant->allocation_authority, grant->storage_authority);
        } else {
            assert(!outcome.sum_payload && !root->symbol);
            printf("  None target=%zu backing=0 allocation=0 storage=0\n",
                   grant->allocation_target);
        }
    }
}

static const NLCheckedLoanPlan *matching_parent(const NLCheckedFragment *f,
                                                NLReferenceFacts ref)
{
    for (NLCheckedNodeId i = 1; i <= nl_checked_node_count(f); ++i) {
        const NLCheckedNodeView *node = node_at(f, i);
        if (node->kind == NL_CHECKED_LOAN_HEADER && node->loan.scope == ref.scope &&
            node->loan.place == ref.place && node->loan.incarnation == ref.incarnation &&
            node->loan.access == NL_ACCESS_READ && !node->loan.is_exclusive &&
            node->loan.body_nonescape_proved)
            return &node->loan;
    }
    return NULL;
}

static void observe_borrow(const NLCheckedFragment *f, NLCheckedNodeId id,
                            const NLCheckedNodeView *match, Counts *counts)
{
    const NLCheckedNodeView *scrutinee = node_at(f, match->initializer);
    const NLSemanticContext *parent_world = nl_checked_context(f);
    assert(scrutinee->result_count == 1);
    const NLReferenceFacts parent = package(parent_world, scrutinee->results[0].value).reference;
    for (size_t i = 0; i < match->item_count; ++i) {
        const NLCheckedFragment *arm = nl_checked_match_arm(f, id, i);
        const NLCheckedNodeView *root = node_at(arm, nl_checked_root(arm));
        if (!root->symbol)
            continue;
        const NLSemanticContext *c = nl_checked_context(arm);
        NLSemanticBindingView binding;
        NLSemanticTypeView type;
        assert(nl_semantic_binding_view(c, root->symbol, &binding));
        assert(nl_semantic_type_view(c, binding.type, &type));
        if (type.target != nl_semantic_domain_type(c))
            continue;
        assert(type.kind == NL_TYPE_REF && type.access == NL_ACCESS_READ && !type.is_exclusive);
        const NLReferenceFacts child = package(c, binding.value).reference;
        assert(child.provenance == NL_PROVENANCE_VALID && child.readable && !child.writable);
        const NLCheckedLoanPlan *loan = matching_parent(f, parent);
        assert(loan);
        NLSemanticScopeView parent_scope, child_scope, after;
        assert(nl_semantic_scope_view(c, parent.scope, &parent_scope) && parent_scope.active);
        assert(nl_semantic_scope_view(c, child.scope, &child_scope) && !child_scope.active &&
               child_scope.parent == loan->scope && !child_scope.parent_authority);
        assert(nl_semantic_scope_view(parent_world, parent.scope, &after) && !after.active);
        NLSemanticOccurrenceView occurrence;
        NLSemanticPlaceView sum, payload;
        assert(nl_semantic_occurrence_view(c, child.occurrence_dependency, &occurrence));
        assert(occurrence.live && occurrence.root == parent.place &&
               occurrence.payload_place == child.place && occurrence.variant == root->variant);
        assert(nl_semantic_place_view(c, parent.place, &sum));
        assert(sum.live && sum.incarnation == parent.incarnation &&
               sum.payload_occurrence == child.occurrence_dependency);
        assert(nl_semantic_place_view(c, child.place, &payload));
        assert(payload.live && payload.parent_sum == parent.place &&
               payload.incarnation == child.incarnation);
        const NLSemanticValueView active_sum = package(c, sum.current_value);
        const NLSemanticValueView token = package(c, payload.current_value);
        NLSemanticDomainView domain;
        assert(active_sum.sum_payload == payload.current_value && token.type == type.target &&
               nl_semantic_domain_view(c, token.domain, &domain) &&
               domain.live && domain.value == payload.current_value);
        assert(nl_semantic_occurrence_view(parent_world, child.occurrence_dependency, &occurrence));
        assert(!occurrence.live);
        printf("named read Domain=%zu parent(place=%zu incarnation=%zu loan_scope=%zu) "
               "occurrence=%zu payload(place=%zu incarnation=%zu child_scope=%zu) "
               "arm_exit(child_closed,parent_active) post_loan(parent_closed,occurrence_ended)\n",
               token.domain, parent.place, parent.incarnation, parent.scope,
               child.occurrence_dependency, child.place, child.incarnation, child.scope);
        ++counts->named_borrows;
    }
}

static void observe_payload_read(const NLCheckedFragment *f, const NLCheckedNodeView *node,
                                  Counts *counts)
{
    const NLSemanticContext *c = nl_checked_context(f);
    const NLCheckedNodeView *a = node_at(f, node->first_argument);
    const NLCheckedNodeView *b = node_at(f, a->next_argument);
    const NLReferenceFacts witness = package(c, b->results[0].value).reference;
    if (!witness.occurrence_dependency)
        return;
    const NLReferenceFacts pointer = package(c, a->results[0].value).reference;
    const NLReferenceFacts result = package(c, node->results[0].value).reference;
    assert(pointer.place == result.place && pointer.incarnation == result.incarnation &&
           result.scope == witness.scope &&
           result.occurrence_dependency == witness.occurrence_dependency &&
           result.readable && !result.writable);
    NLSemanticOccurrenceView occurrence;
    assert(nl_semantic_occurrence_view(c, witness.occurrence_dependency, &occurrence));
    if (!occurrence.live) {
        printf("  historical replay read after occurrence=%zu ended\n",
               witness.occurrence_dependency);
        return;
    }
    NLSemanticPlaceView place;
    NLSemanticBackingView backing;
    assert(nl_semantic_place_view(c, result.place, &place));
    assert(place.live && place.incarnation == result.incarnation &&
           place.governing_domain == node->lifetime_domain);
    assert(nl_semantic_backing_view(c, place.placement.region, &backing));
    assert(backing.live && backing.ordinary_read && place.placement.region == node->lifetime_range.region &&
           place.placement.start == node->lifetime_range.start &&
           place.placement.length == node->lifetime_range.length);
    printf("payload read Domain=%zu occurrence=%zu scope=%zu place=%zu incarnation=%zu "
           "backing=%zu range=[%zu,%zu)\n", node->lifetime_domain,
           result.occurrence_dependency, result.scope, result.place, result.incarnation,
           place.placement.region, place.placement.start,
           place.placement.start + place.placement.length);
    ++counts->payload_reads;
}

static void walk(const NLCheckedFragment *entry, const NLCheckedFragment *f, Counts *counts)
{
    for (NLCheckedNodeId id = 1; id <= nl_checked_node_count(f); ++id) {
        const NLCheckedNodeView *node = node_at(f, id);
        observe_release(f, node);
        if (node->kind == NL_CHECKED_REF_FROM_PTR)
            observe_payload_read(f, node, counts);
        if (node->kind == NL_CHECKED_MATCH) {
            if (node->borrowed_match)
                observe_borrow(f, id, node, counts);
            if (node->initializer) {
                const NLCheckedNodeView *trial = node_at(f, node->initializer);
                if (trial->kind == NL_CHECKED_TRY_ALLOCATE_ONE) {
                    observe_trial(entry, f, id, node, trial);
                    ++counts->trials;
                }
            }
            for (size_t arm = 0; arm < node->item_count; ++arm) {
                const NLCheckedFragment *child = nl_checked_match_arm(f, id, arm);
                assert(child);
                walk(entry, child, counts);
            }
        } else if (node->kind == NL_CHECKED_REGISTERED_CALL) {
            const NLCheckedFragment *body = nl_checked_call_body(f, id);
            if (body)
                walk(entry, body, counts);
        }
    }
}

int main(int argc, char **argv)
{
    if (argc != 2)
        return 2;
    TestNode checked = {0};
    if (!node_checked_load(argv[1], &checked))
        return 1;
    Counts counts = {0};
    walk(checked.entry, checked.entry, &counts);
    printf("trials=%zu named_borrows=%zu payload_reads=%zu\n",
           counts.trials, counts.named_borrows, counts.payload_reads);
    node_checked_destroy(&checked);
    return 0;
}
