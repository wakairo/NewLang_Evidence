#!/usr/bin/env python3
"""Read the proof result, guarded path and value identities without changing CHECK."""
from pathlib import Path
import sys

file = Path(sys.argv[1]) / "src" / "semantic_check.c"
text = file.read_text()
anchor = '        if (nl_integer_range_empty(index) || index.upper >= length) {'
assert text.count(anchor) == 1
probe = r'''
        fprintf(stderr, "SPAN-PROOF op=%zu:%zu span=%zu index=%zu "
                "root=%zu inc=%zu current=%zu len_value=%zu len_limit=%zu "
                "scope=%zu index_bounds=%" PRIu64 ":%" PRIu64 " status=%s\n",
                s->span.start_byte, s->span.end_byte, (size_t)values[0],
                (size_t)values[1], (size_t)base.reference.place,
                (size_t)base.reference.incarnation, (size_t)root.current_value,
                (size_t)base.length_value, length, (size_t)base.reference.scope,
                index.lower, index.upper,
                !nl_integer_range_empty(index) && index.upper < length ? "proved" : "refused");
        for (const IntegerGuardPath *p = check->integer_guard_path; p; p = p->outer) {
            const NLCheckedNodeView *guard = nl_checked_node_view(p->guard.owner, p->guard.site);
            if (guard) {
                fprintf(stderr, "SPAN-GUARD site=%zu:%zu arm=%zu kind=%d\n",
                        guard->span.start_byte, guard->span.end_byte,
                        p->guard.arm, (int)guard->kind);
                const NLCheckedNodeView *predicate = guard->kind == NL_CHECKED_IF
                    ? nl_checked_node_view(p->guard.owner, guard->initializer) : NULL;
                NLSourceView spelling;
                if (predicate && nl_source_view(p->guard.owner->source,
                                                predicate->span, &spelling))
                    fprintf(stderr, "SPAN-PREDICATE %.*s\n", (int)spelling.length,
                            (const char *)spelling.bytes);
            }
        }
'''
file.write_text(text.replace(anchor, probe + anchor))

file = file.parent / "integer_guard.c"
text = file.read_text()
anchor = "    if (below)\n        *range = (NLIntegerRange){0, span.span_length - 1};"
assert text.count(anchor) == 1
probe = '    fprintf(stderr, "SPAN-LINEAR goal=index_below_length proved=%d\\n", below);\n'
file.write_text(text.replace(anchor, probe + anchor))
