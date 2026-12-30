#!/usr/bin/env python3
"""Insert a read-only probe around the existing check and consume."""
from pathlib import Path
import sys

path = Path(sys.argv[1]) / "src" / "semantic_check.c"
content = path.read_text()
anchor = "static NLCheckedNodeId binding_use(Check *check, NLSymbolId symbol,"
probe = r'''
static void donor_observe(const char *phase, const NLSemanticContext *c,
                          NLSymbolId symbol, NLSourceSpan span)
{
    const NLSemanticBindingView b = c->bindings[symbol - 1].view;
    const NLSemanticPlaceView p = c->places[b.place - 1];
    const NLSemanticValueView v = c->values[b.value - 1];
    if (v.field_count != 3)
        return;
    const NLSemanticValueView pointer = c->values[v.fields[0] - 1];
    const NLSemanticValueView alloc = c->values[v.fields[1] - 1];
    const NLSemanticValueView domain = c->values[v.fields[2] - 1];
    if (!alloc.allocation_region || !domain.domain || !pointer.reference.place)
        return;
    const NLSemanticPlaceView root = c->places[pointer.reference.place - 1];
    fprintf(stderr, "DONOR %s %zu:%zu available=%d place=%zu place_live=%d "
            "place_incarnation=%zu current=%zu fact=%zu package=%zu "
            "carrier=%d owner_place=%zu members=%zu,%zu,%zu root=%zu "
            "root_live=%d incarnation=%zu alloc=%zu domain=%zu domain_live=%d loans=",
            phase, span.start_byte, span.end_byte, b.availability,
            (size_t)b.place, p.live, (size_t)p.incarnation,
            (size_t)p.current_value, (size_t)p.current_fact, (size_t)b.value,
            v.carrier, (size_t)v.owner_place, (size_t)v.fields[0],
            (size_t)v.fields[1], (size_t)v.fields[2], (size_t)pointer.reference.place,
            root.live, (size_t)pointer.reference.incarnation,
            (size_t)alloc.allocation_region, (size_t)domain.domain,
            c->domains[domain.domain - 1].live);
    for (size_t i = 0; i < c->value_count; ++i) {
        const NLSemanticValueView candidate = c->values[i];
        if (candidate.carrier == NL_CARRIER_ENDED ||
            (c->types[candidate.type - 1].view.kind != NL_TYPE_REF &&
             c->types[candidate.type - 1].view.kind != NL_TYPE_SPAN))
            continue;
        for (size_t j = 0; j < nl_sem_ref_count(candidate); ++j) {
            const NLReferenceFacts f = nl_sem_ref_fact(candidate, j);
            if (f.place && f.scope && scope_active(c, f.scope) &&
                nl_fixed_overlap(c, f.place, b.place))
                fprintf(stderr, "%zu:%zu:%zu:%zu,", i + 1, (size_t)f.place,
                        (size_t)f.incarnation, (size_t)f.scope);
        }
    }
    fputc('\n', stderr);
}

'''
before = '''        if (conflicts(check, binding.place, PLACE_END, 0, span)) {
            return 0;
        }
        nl_sum_detach(c, binding.place);'''
after = '''        donor_observe("before", c, symbol, span);
        if (conflicts(check, binding.place, PLACE_END, 0, span)) {
            donor_observe("rejected", c, symbol, span);
            return 0;
        }
        nl_sum_detach(c, binding.place);'''
end = '''        c->values[value - 1].owner_place = 0;
    }
    const NLSemanticValueView original'''
assert all(content.count(marker) == 1 for marker in (anchor, before, end))
content = content.replace(anchor, probe + anchor).replace(before, after)
content = content.replace(end, end.replace("    }", '        donor_observe("consumed", c, symbol, span);\n    }'))
path.write_text(content)
