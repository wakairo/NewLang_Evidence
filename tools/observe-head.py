"""Read only, after successful validation and at use sites in an isolated copy."""
from pathlib import Path
import sys

root = Path(sys.argv[1]) / 'src'

def insert(path, old, new):
    item = root / path
    content = item.read_text()
    assert content.count(old) == 1, (path, old)
    item.write_text(content.replace(old, new))

insert('h_origin_internal.c',
       '''    p->owner_if = id;
    return NL_CHECK_OK;''',
       r'''    p->owner_if = id;
    fprintf(stderr, "F30 note_if site=%zu arm_arg=%zu body_arg=%zu\n",
            (size_t)id, arm, (size_t)body_id);
    return NL_CHECK_OK;''')
insert('semantic_check.c',
       '''        if (nl_h_owner_has_replay(artifact, artifact->arms[i].match))
            continue;''',
       r'''        if (nl_h_owner_has_replay(artifact, artifact->arms[i].match)) {
            fprintf(stderr, "F30 prior_check site=%zu skip=1\n",
                    (size_t)artifact->arms[i].match);
            continue;
        }''')
insert('semantic_check.c',
       '''    return host(
               check,
               nl_h_owner_note_replay(check->artifact, id, choice->arm, replay),''',
       r'''    fprintf(stderr, "F30 selected site=%zu arm=%zu actual=%zu representative=%zu returning=%u\n",
            (size_t)id, choice->arm, (size_t)actual.value,
            normal ? (size_t)conditional->results[0].value : 0, (unsigned)body.terminates);
    return host(
               check,
               nl_h_owner_note_replay(check->artifact, id, choice->arm, replay),''')
insert('semantic_check.c',
       '''        owner_choice_frame(body, before, body->context, result.value, true,
                           span))
        return true;''',
       r'''        owner_choice_frame(body, before, body->context, result.value, true,
                           span)) {
        fprintf(stderr, "F30 actual_result definition=%u arm=%zu actual=%zu selected=%zu returns=%u exits=%zu\n",
                (unsigned)body->definition, choice->arm, (size_t)result.value,
                (size_t)choice->selected, (unsigned)body->terminated,
                nl_control_exits_count(body->artifact->exits));
        return true;
    }''')
insert('semantic_check.c',
       '''    nl_h_origin_take_body(caller->artifact, body.artifact, call_id, count);
    return true;
failure:''',
       r'''    nl_h_origin_take_body(caller->artifact, body.artifact, call_id, count);
    if (owner_selector)
        fprintf(stderr, "F30 body_commit function_id=%zu call=%zu actual=%zu definition=%u\n",
                (size_t)body.body_function, (size_t)call_id,
                (size_t)nl_checked_node_view(caller->artifact, call_id)->results[0].value,
                (unsigned)body.definition);
    return true;
failure:''')
insert('main.c',
       '''    const NLEntryEvidence evidence = nl_h_custody_entry_evidence(entry);
    if (evidence == NL_ENTRY_EVIDENCE_INVALID ||''',
       r'''    const NLEntryEvidence evidence = nl_h_custody_entry_evidence(entry);
    fprintf(stderr, "F30 entry_evidence value=%u\n", (unsigned)evidence);
    if (evidence == NL_ENTRY_EVIDENCE_INVALID ||''')
