"""Add reads at publication boundaries in a separate compiler build."""
from pathlib import Path
import sys

root=Path(sys.argv[1])/'src'

def change(path, old, new):
    p=root/path
    text=p.read_text()
    assert text.count(old)==1,(path,old)
    p.write_text(text.replace(old,new))

change('semantic_check.c','''        owner_choice_frame(body, before, body->context, result.value, true,
                           span))
        return true;''',
r'''        owner_choice_frame(body, before, body->context, result.value, true,
                           span)) {
        fprintf(stderr, "F30 function_result definition=%u arm=%zu actual=%zu selected=%zu terminates=%u exits=%zu\n",
                (unsigned)body->definition, choice->arm, (size_t)result.value,
                (size_t)choice->selected, (unsigned)body->terminated,
                nl_control_exits_count(body->artifact->exits));
        return true;
    }''')
change('semantic_check.c','''        if (nl_h_owner_replay(artifact, artifact->arms[i].match, NULL))
            continue;''',
r'''        if (nl_h_owner_replay(artifact, artifact->arms[i].match, NULL)) {
            fprintf(stderr, "F30 exit_scan site=%zu prior_owner_check=1 skipped=1\n",
                    (size_t)artifact->arms[i].match);
            continue;
        }
        if (check->owner_choice && parent->kind == NL_CHECKED_IF)
            fprintf(stderr, "F30 exit_scan site=%zu prior_owner_check=0 skipped=0\n",
                    (size_t)artifact->arms[i].match);''')
change('semantic_check.c','''    nl_h_origin_take_body(caller->artifact, body.artifact, call_id, count);
    return true;
failure:''',
r'''    nl_h_origin_take_body(caller->artifact, body.artifact, call_id, count);
    if (owner_selector)
        fprintf(stderr, "F30 body_published function_id=%zu call=%zu actual=%zu definition=%u\n",
                (size_t)body.body_function, (size_t)call_id,
                (size_t)nl_checked_node_view(caller->artifact, call_id)->results[0].value,
                (unsigned)body.definition);
    return true;
failure:''')
change('h_origin_internal.c','''    if (out)
        *out = p->owner_replay;
    return true;''',
r'''    fprintf(stderr, "F30 replay_read site=%zu arm=%zu asks_details=%u\n",
            (size_t)id, p->owner_replay.arm, (unsigned)(out != NULL));
    if (out)
        *out = p->owner_replay;
    return true;''')
change('main.c','''        if (emit_grants(output, entry, entry_body, path, &result))
            goto cleanup;''',
r'''        if (emit_grants(output, entry, entry_body, path, &result)) {
            fprintf(stderr, "F30 emit grants result=%d\n", result);
            goto cleanup;
        }''')
change('main.c','''    const NLEntryEvidence evidence = nl_h_custody_entry_evidence(entry);
    if (evidence == NL_ENTRY_EVIDENCE_INVALID ||''',
r'''    const NLEntryEvidence evidence = nl_h_custody_entry_evidence(entry);
    fprintf(stderr, "F30 entry_evidence value=%u\n", (unsigned)evidence);
    if (evidence == NL_ENTRY_EVIDENCE_INVALID ||''')
