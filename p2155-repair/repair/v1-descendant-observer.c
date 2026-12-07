#include "semantic_internal.h"
#include "node_checked.h"

NLCheckStatus __real_nl_fixed_change(NLSemanticContext *, NLPlaceId, NLValueId,
                                    bool);
NLCheckStatus __wrap_nl_fixed_change(NLSemanticContext *c, NLPlaceId child,
                                    NLValueId incoming, bool discard)
{
    const NLSemanticPlaceView before = c->places[child - 1];
    printf("before child %zu fields %zu/%zu validation %d\n", child,
           before.fixed_field_count, c->types[before.type - 1].view.field_count,
           nl_fixed_validate(c));
    const NLCheckStatus status =
        __real_nl_fixed_change(c, child, incoming, discard);
    const NLSemanticPlaceView after = c->places[child - 1];
    printf("after child %zu fields %zu/%zu validation %d change %d\n", child,
           after.fixed_field_count, c->types[after.type - 1].view.field_count,
           nl_fixed_validate(c), status);
    return status;
}

int main(int argc, char **argv)
{
    TestNode checked = {0};
    const bool ok = argc == 2 && node_checked_load(argv[1], &checked);
    if (ok)
        printf("proof %d\n", nl_checked_proof_class(checked.entry));
    node_checked_destroy(&checked);
    return ok ? 0 : 1;
}
