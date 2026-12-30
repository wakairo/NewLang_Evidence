#!/usr/bin/env python3
"""Read issuance and the later PLACE_END permission input for a OneBacking."""
from pathlib import Path
import sys

file = Path(sys.argv[1]) / "src" / "semantic_check.c"
text = file.read_text()
anchor = "static NLCheckedNodeId binding_use(Check *check, NLSymbolId symbol,"
helper = r'''
static void choice_observe(const char *phase, const NLSemanticContext *c,
                           NLValueId value, NLSourceSpan span, size_t side)
{
    NLSemanticValueView package;
    if (!nl_semantic_value_view(c, value, &package) || package.field_count != 2 ||
        !c->types[package.type - 1].one_backing_target)
        return;
    const NLSemanticValueView alloc = c->values[package.fields[0] - 1];
    const NLSemanticValueView raw = c->values[package.fields[1] - 1];
    fprintf(stderr, "CHOSEN-OWNER %s span=%zu:%zu side=%zu package=%zu place=%zu "
            "allocation=%zu backing=%zu range_backing=%zu\n",
            phase, span.start_byte, span.end_byte, side, (size_t)value,
            (size_t)package.owner_place, (size_t)package.fields[0],
            (size_t)alloc.allocation_region, (size_t)raw.occupancy.region);
}
'''
before = '''        if (conflicts(check, binding.place, PLACE_END, 0, span)) {
            return 0;
        }
        nl_sum_detach(c, binding.place);'''
after = '''        choice_observe("permission-input", c, binding.value, span, 0);
        if (conflicts(check, binding.place, PLACE_END, 0, span)) {
            choice_observe("permission-refused", c, binding.value, span, 0);
            return 0;
        }
        choice_observe("permission-accepted", c, binding.value, span, 0);
        nl_sum_detach(c, binding.place);'''
choice = '''    return host(check,
                nl_h_owner_select(check->artifact, id,'''
record = '''    for (size_t i = 0; i < 2; ++i)
        choice_observe("arm", edges[i]->context, result[i].value, span, i);
    choice_observe("replay", c, actual.value, span, choice->arm);
'''
assert all(text.count(p) == 1 for p in (anchor, before, choice))
file.write_text(text.replace(anchor, helper + anchor).replace(before, after).replace(choice, record + choice))
