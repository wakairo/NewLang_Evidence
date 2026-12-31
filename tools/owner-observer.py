"""Log the reached and selected identities after the existing owner test succeeds."""
import sys
from pathlib import Path
p = Path(sys.argv[1]) / 'src/c17_copy_call_internal.h'
s = p.read_text()
anchor = '''        *widened = peer_only != 0;
        if (getenv("P2655_C17_PATH_DIR"))'''
replace = r'''        *widened = peer_only != 0;
        if (getenv("P2655_C17_PATH_DIR")) {
            const NLSemanticValueView x = post->values[original.sum_payload - 1];
            const NLSemanticValueView y = c->values[selected.sum_payload - 1];
            size_t indexes[3];
            if (nl_custody_owner_fields(post, x.type, indexes)) {
                const NLReferenceFacts xr = post->values[x.fields[indexes[0]] - 1].reference;
                const NLReferenceFacts yr = c->values[y.fields[indexes[0]] - 1].reference;
                fprintf(stderr,
                        "F31-owner arm=%zu tag=%zu old=%zu/%zu/%zu/%zu new=%zu/%zu/%zu/%zu\n",
                        choice->variant, owned, (size_t)xr.place, (size_t)xr.incarnation,
                        (size_t)post->values[x.fields[indexes[1]] - 1].allocation_region,
                        (size_t)post->values[x.fields[indexes[2]] - 1].domain,
                        (size_t)yr.place, (size_t)yr.incarnation,
                        (size_t)c->values[y.fields[indexes[1]] - 1].allocation_region,
                        (size_t)c->values[y.fields[indexes[2]] - 1].domain);
            }
        }
        if (getenv("P2655_C17_PATH_DIR"))'''
assert s.count(anchor) == 1
p.write_text(s.replace(anchor, replace))
