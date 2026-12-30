#!/usr/bin/env python3
"""Eliminate the unconsumed payload of an internal replay record for comparison."""
from pathlib import Path
import sys

root = Path(sys.argv[1]) / "src"

def update(name, substitutions):
    path = root / name
    text = path.read_text()
    for old, new in substitutions:
        assert text.count(old) == 1, (name, old)
        text = text.replace(old, new, 1)
    path.write_text(text)

update("h_origin_internal.h", [(
"""typedef struct {
    size_t arm;
    NLCheckedNodeId body;
} NLOwnerReplay;
/* The original IF owns its actual edges. C17 follows this private replay
 * within the individual caller world. */
NLCheckStatus nl_h_owner_select(NLCheckedFragment *, NLCheckedNodeId,
                                NLOwnerReplay);
bool nl_h_owner_replay(const NLCheckedFragment *, NLCheckedNodeId,
                       NLOwnerReplay *);""",
"""/* A checked owner IF already published the chosen arm through its
 * caller-specific replay. Do not also collect its original branch exits. */
NLCheckStatus nl_h_owner_note_replay(NLCheckedFragment *, NLCheckedNodeId,
                                     size_t arm, NLCheckedNodeId body);
bool nl_h_owner_has_replay(const NLCheckedFragment *, NLCheckedNodeId);""",
)])

update("h_origin_internal.c", [
    ("    NLOwnerReplay owner_replay;\n", ""),
    ("""NLCheckStatus nl_h_owner_select(NLCheckedFragment *f, NLCheckedNodeId id,
                                NLOwnerReplay replay)""",
     """NLCheckStatus nl_h_owner_note_replay(NLCheckedFragment *f, NLCheckedNodeId id,
                                     size_t arm, NLCheckedNodeId body_id)"""),
    ("id || replay.arm >= 2", "id || arm >= 2"),
    ("nl_checked_node_view(f, replay.body)", "nl_checked_node_view(f, body_id)"),
    ("    p->owner_replay = replay;\n", ""),
    ("""bool nl_h_owner_replay(const NLCheckedFragment *f, NLCheckedNodeId id,
                       NLOwnerReplay *out)
{
    const CustodyParent *p = f ? custody_parent(f->h_origin, f) : NULL;
    if (!p || !id || p->owner_if != id)
        return false;
    if (out)
        *out = p->owner_replay;
    return true;
}""",
     """bool nl_h_owner_has_replay(const NLCheckedFragment *f, NLCheckedNodeId id)
{
    const CustodyParent *p = f ? custody_parent(f->h_origin, f) : NULL;
    return p && id && p->owner_if == id;
}"""),
])
update("semantic_check.c", [
    ("""nl_h_owner_select(check->artifact, id,
                                  (NLOwnerReplay){choice->arm, replay})""",
     """nl_h_owner_note_replay(check->artifact, id, choice->arm,
                                       replay)"""),
    ("nl_h_owner_replay(artifact, artifact->arms[i].match, NULL)",
     "nl_h_owner_has_replay(artifact, artifact->arms[i].match)"),
])
