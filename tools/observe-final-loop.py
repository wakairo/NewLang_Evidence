"""Read the fixed compiler's loop-exit evidence on an isolated build."""
from pathlib import Path
import sys

root=Path(sys.argv[1])/'src'
control=root/'control.c'
original=control.read_text()
assert '#include <stdio.h>' not in original
original='#include <stdio.h>\n'+original
old='''    return state && place > state->context->place_count &&
           place <= state->places_before_projection;'''
new=r'''    const bool dropped = state && place > state->context->place_count &&
                         place <= state->places_before_projection;
    if (!dropped)
        return false;
    const char *mode = getenv("F29_CARRIER_MODE");
    if (mode && !strcmp(mode, "loop-state")) {
        fprintf(stderr, "F29 omitted dropped-place-witness place=%zu\n", (size_t)place);
        return false;
    }
    return true;'''
assert original.count(old)==1
control.write_text(original.replace(old,new))
sem=root/'semantic_check.c'
s=sem.read_text()
old='''        if ((every_exit || returning) && !(returning && c->unreached_return) &&
            (!custody_sum_ended(c, exit) ||
             !custody_closed_resources(
                 c, exit,
                 nl_control_state_dropped_place(edge->state, exit.root))))
            return false;'''
new=r'''        if ((every_exit || returning) && !(returning && c->unreached_return)) {
            if (!custody_sum_ended(c, exit))
                return false;
            const bool dropped = nl_control_state_dropped_place(edge->state, exit.root);
            if (!custody_closed_resources(c, exit, dropped))
                return false;
            if (dropped)
                fprintf(stderr, "F29 closed_dropped kind=%u root=%zu cap=%zu backing=%zu domain=%zu\n",
                        (unsigned)edge->kind, (size_t)exit.root, c->place_count,
                        (size_t)exit.backing, (size_t)exit.domain);
        }'''
assert s.count(old)==1
sem.write_text(s.replace(old,new))
emit=root/'c17_copy_call_internal.h'
s=emit.read_text()
old='''                                                 &first))
                parent = owner;'''
new=r'''                                                 &first)) {
                fprintf(stderr, "F29 c17_loop_parent site=%zu arm=%zu start=%zu\n",
                        (size_t)f->result_match_node, f->result_match_arm_index, first);
                parent = owner;
            }'''
assert s.count(old)==1
emit.write_text(s.replace(old,new))
