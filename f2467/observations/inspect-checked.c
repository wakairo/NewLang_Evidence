#include <assert.h>
#include "node_checked.h"
#include "newlang/raw_storage.h"

typedef struct Frame {
    const NLCheckedFragment *fragment;
    const struct Frame *outer;
} Frame;

typedef struct {
    size_t alternatives, empty_slots, results, bound_trials;
} Observations;

static NLSemanticValueView value_at(const NLCheckedFragment *fragment,
                                    const NLCheckedNodeView *node)
{
    NLSemanticValueView value = {0};
    assert(node && node->result_count == 1);
    assert(nl_semantic_value_view(nl_checked_context(fragment),
                                 node->results[0].value, &value));
    return value;
}

static const NLCheckedLoanPlan *source_loan(const Frame *frame,
                                             NLReferenceFacts witness,
                                             NLDomainId domain)
{
    for (; frame; frame = frame->outer) {
        for (NLCheckedNodeId i = 1; i <= nl_checked_node_count(frame->fragment); ++i) {
            const NLCheckedNodeView *n = nl_checked_node_view(frame->fragment, i);
            const NLCheckedLoanPlan *loan = &n->loan;
            if (n->kind == NL_CHECKED_LOAN_HEADER && loan->domain == domain &&
                loan->place == witness.place &&
                loan->incarnation == witness.incarnation &&
                loan->scope == witness.scope && !loan->is_exclusive &&
                loan->access == NL_ACCESS_READ && loan->body_nonescape_proved &&
                loan->prevent_lifetime_end && loan->ref_symbol)
                return loan;
        }
    }
    return NULL;
}

static void observe_link(const Frame *frame, const NLCheckedNodeView *node,
                          Observations *counts)
{
    const NLCheckedFragment *f = frame->fragment;
    const NLSemanticContext *c = nl_checked_context(f);
    const NLSemanticValueView issued = value_at(f, node);
    if (!issued.reference_count)
        return;
    const NLCheckedNodeView *first = nl_checked_node_view(f, node->first_argument);
    const NLCheckedNodeView *second = nl_checked_node_view(f, first->next_argument);
    const NLSemanticValueView pointer = value_at(f, first);
    const NLSemanticValueView witness = value_at(f, second);
    const NLDomainId domain = node->lifetime_domain;
    assert(pointer.reference_count == issued.reference_count && domain);
    assert(!witness.reference_count && witness.reference.scope);
    const NLCheckedLoanPlan *loan = source_loan(frame, witness.reference, domain);
    assert(loan);
    assert(!node->lifetime_place && !node->lifetime_range.region);
    printf("read byte=%zu D%zu loan(place=%zu incarnation=%zu scope=%zu):\n",
           node->span.start_byte, domain, loan->place, loan->incarnation, loan->scope);
    for (size_t i = 0; i < issued.reference_count; ++i) {
        const NLReferenceFacts from = pointer.references[i];
        const NLReferenceFacts to = issued.references[i];
        NLSemanticPlaceView place;
        NLSemanticBackingView backing;
        assert(from.place == to.place && from.incarnation == to.incarnation);
        assert(!from.scope && to.scope == loan->scope && to.readable && !to.writable);
        assert(nl_semantic_place_view(c, to.place, &place));
        assert(place.live && place.independent_root && !place.unreached &&
              place.incarnation == to.incarnation && place.governing_domain == domain);
        assert(nl_semantic_backing_view(c, place.placement.region, &backing));
        assert(backing.live && backing.ordinary_read);
        assert(place.placement.start <= backing.size &&
              place.placement.length <= backing.size - place.placement.start);
        printf("  origin(place=%zu incarnation=%zu backing=%zu start=%zu length=%zu)\n",
               to.place, to.incarnation, place.placement.region, place.placement.start,
               place.placement.length);
        ++counts->alternatives;
    }
}

static void observe_match(const NLCheckedFragment *f, NLCheckedNodeId id,
                           const NLCheckedNodeView *node, Observations *counts)
{
    const NLCheckedNodeView *trial = nl_checked_node_view(f, node->initializer);
    if (!trial || trial->kind != NL_CHECKED_TRY_ALLOCATE_ONE)
        return;
    assert(trial->allocation_trial && !trial->result_count);
    if (trial->symbol) {
        ++counts->bound_trials;
        assert(trial->span.start_byte < node->span.start_byte);
        printf("bound trial node=%zu byte=%zu consuming match byte=%zu\n",
               node->initializer, trial->span.start_byte, node->span.start_byte);
    }
    for (size_t i = 0; i < 2; ++i) {
        const NLCheckedFragment *arm = nl_checked_match_arm(f, id, i);
        const NLCheckedNodeView *root = nl_checked_node_view(arm, nl_checked_root(arm));
        const NLCheckedNodeView *block = nl_checked_node_view(arm, root->tail);
        assert(root->result_count == block->result_count);
        if (root->result_count != 0) {
            assert(root->results[0].value == block->results[0].value &&
                  root->results[0].type == block->results[0].type);
            ++counts->results;
            printf("grant arm byte=%zu %s real result type=%zu value=%zu\n",
                   node->span.start_byte, i ? "Some" : "None",
                   root->results[0].type, root->results[0].value);
        } else if (root->results[0].type != block->results[0].type) {
            assert(!root->results[0].value && !block->results[0].value);
            ++counts->empty_slots;
            printf("grant arm byte=%zu %s empty slots type=%zu/%zu terminates=%d\n",
                   node->span.start_byte, i ? "Some" : "None",
                   root->results[0].type, block->results[0].type, root->terminates);
        }
        const NLCheckedNodeView *grant = nl_checked_node_view(arm, 1);
        assert(grant && grant->allocation_success == (i == 1));
        assert((grant->backing != 0) == (i == 1));
        assert((grant->allocation_authority != 0) == (i == 1));
        assert((grant->storage_authority != 0) == (i == 1));
        if (trial->symbol)
            printf("  %s grant: backing=%zu allocation=%zu storage=%zu\n",
                   i ? "Some" : "None", grant->backing, grant->allocation_authority,
                   grant->storage_authority);
    }
}

static NLDomainId domain_payload(const NLCheckedFragment *f,
                                  const NLCheckedNodeView *node)
{
    if (!node || node->result_count != 1)
        return 0;
    const NLSemanticContext *c = nl_checked_context(f);
    NLSemanticTypeView type;
    if (!nl_semantic_type_view(c, node->type, &type) || type.kind != NL_TYPE_SUM)
        return 0;
    const NLSemanticValueView sum = value_at(f, node);
    NLSemanticValueView payload;
    if (!sum.sum_payload || !nl_semantic_value_view(c, sum.sum_payload, &payload) ||
        payload.type != nl_semantic_domain_type(c))
        return 0;
    assert(!type.is_copy && !type.is_discardable && payload.domain);
    return payload.domain;
}

static void observe_domain(const NLCheckedFragment *f, NLCheckedNodeId id,
                            const NLCheckedNodeView *node)
{
    if (node->kind == NL_CHECKED_REGISTERED_CALL ||
        node->kind == NL_CHECKED_SUM_CONSTRUCTOR) {
        const NLDomainId out = domain_payload(f, node);
        if (!out)
            return;
        if (node->kind == NL_CHECKED_REGISTERED_CALL) {
            const NLDomainId in = domain_payload(
                f, nl_checked_node_view(f, node->first_argument));
            assert(in == out);
            printf("sum call byte=%zu D%zu -> D%zu\n", node->span.start_byte, in, out);
        } else {
            printf("sum constructor byte=%zu D%zu\n", node->span.start_byte, out);
        }
    } else if (node->kind == NL_CHECKED_INITIALIZE ||
               node->kind == NL_CHECKED_DESTROY) {
        printf("%s D%zu place=%zu incarnation=%zu backing=%zu\n",
               node->kind == NL_CHECKED_INITIALIZE ? "initialize" : "destroy",
               node->lifetime_domain, node->lifetime_place,
               node->lifetime_incarnation, node->lifetime_range.region);
    } else if (node->kind == NL_CHECKED_MATCH && node->borrowed_match) {
        for (size_t i = 0; i < node->item_count; ++i) {
            const NLCheckedFragment *arm = nl_checked_match_arm(f, id, i);
            const NLCheckedNodeView *root =
                nl_checked_node_view(arm, nl_checked_root(arm));
            printf("borrowed match byte=%zu arm=%zu binder=%zu\n",
                   node->span.start_byte, i, root->symbol);
        }
    }
}

static void walk(const Frame *frame, Observations *counts)
{
    const NLCheckedFragment *f = frame->fragment;
    for (NLCheckedNodeId i = 1; i <= nl_checked_node_count(f); ++i) {
        const NLCheckedNodeView *node = nl_checked_node_view(f, i);
        observe_domain(f, i, node);
        if (node->kind == NL_CHECKED_REF_FROM_PTR)
            observe_link(frame, node, counts);
        if (node->kind == NL_CHECKED_MATCH)
            observe_match(f, i, node, counts);
        if (node->kind == NL_CHECKED_REGISTERED_CALL) {
            const NLCheckedFragment *body = nl_checked_call_body(f, i);
            if (body)
                walk(&(Frame){body, frame}, counts);
        }
        size_t arms = node->kind == NL_CHECKED_MATCH ? node->item_count :
                      node->kind == NL_CHECKED_IF ? 2 : 0;
        for (size_t a = 0; a < arms; ++a) {
            const NLCheckedFragment *arm = node->kind == NL_CHECKED_MATCH
                ? nl_checked_match_arm(f, i, a) : nl_checked_if_arm(f, i, a);
            assert(arm);
            walk(&(Frame){arm, frame}, counts);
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
    Observations counts = {0};
    printf("proof-class=%d unit-type=%zu\n", nl_checked_proof_class(checked.entry),
           nl_semantic_unit_type(checked.context));
    walk(&(Frame){checked.entry, NULL}, &counts);
    printf("observed alternatives=%zu empty-slot-differences=%zu real-results=%zu bound-trials=%zu\n",
           counts.alternatives, counts.empty_slots, counts.results, counts.bound_trials);
    node_checked_destroy(&checked);
    return 0;
}
