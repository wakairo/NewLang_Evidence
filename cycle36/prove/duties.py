"""What has to be shown, told before anyone is asked (#2704).

    python3 duties.py --compiler newlangc SOURCE [--rules FILE]
    python3 duties.py --compiler newlangc SOURCE [--rules FILE] --answers JSON

The list comes from the IR alone, without a solver. With --answers the record of
`prove.py --json` is laid beside it, and each duty is one of
    confirmed    proved, for this source, compiler and width, from premises that
                 are themselves confirmed
    conditional  proved for the runs that pass an assert or operation before it,
                 which is itself not confirmed
    assumed      proved, but only under what came from outside (`requires`)
    failed       with an input that breaks it
    open         the answer is no proof, or rests on a duty that is open
    missing      nobody answered
    rejected     the answer is for something else, or its premise is no premise
The exit status is 0 only if each duty is `confirmed` and the list is whole."""
import argparse
import json
import re
import sys

import ir
import rules as contracts
from prove import SOLID, key, sha


def texts(unit, o):
    """The duties that the compiler lists for one operation, in words."""
    what, t = unit.source(o["at"]), unit.types.get(o.get("type"))
    return [{"divisor is not 0": "the divisor of %s is not 0" % what,
             "count is below the width":
                 "the count of %s is below %s" % (what, t and t.bits),
             "result fits": "%s fits %s" % (
                 what if o["op"] == "convert" else "the result of " + what,
                 t and t.name),
             "it is true": what}[x] for x in o.get("needs", [])]


def listed(unit, rules, start=None):
    """(duties, places where the list stops short). With `start`, they are those
    of the runs of that function, with each call opened where it stands."""
    duties, gaps = [], []
    if not unit.tail["finished"] and all(f["checked"] for f in
                                         unit.functions.values()):
        gaps.append({"function": "?", "at": "?", "why": "the compiler "
                     "refuses the source outside of these functions"})
    for name, f in unit.functions.items():
        if f["foreign"] or start and name != start:
            continue
        if f.get("unread"):
            gaps.append({"function": name, "at": "?", "why": "the compiler "
                         "stopped before it came to this function"})
            continue
        if not f["checked"]:
            gaps.append({"function": name, "at": unit.place(f["refused"]),
                         "why": "the compiler stopped here, so the rest of "
                                "the definition is not listed"})
            continue
        own = rules.get(name, {"requires": [], "ensures": []})
        chain = []

        def add(kind, at, needs, path, before, name=name):
            d = {"function": name, "kind": kind, "at": unit.place(at),
                 "byte": list(at), "needs": needs, "path": list(path)}
            if chain:
                d["through"] = [unit.place(c) for c, _ in chain]
                d["in"] = chain[-1][1]
            d["premises"] = [key(b) for b in before]
            duties.append(d)
            if kind != "ensures":
                before.append(d)

        def region(ops, path, before, values):
            """Returns whether the run goes on after it."""
            for o in ops:
                op = o["op"]
                if "out" in o:
                    values[o["out"]] = o
                if op in ("left", "return"):
                    if op == "return":
                        for text, _ in [] if chain else own["ensures"]:
                            add("ensures", o["at"], text, path, before)
                    return False
                if op == "yield":
                    return True
                if op == "unsupported":
                    gaps.append({"function": name, "at": unit.place(o["at"]),
                                 "why": "no meaning for `%s`"
                                        % unit.source(o["at"])[:60]})
                elif op == "assert":
                    for needs in texts(unit, o):
                        add("assert", o["at"], needs, path, before)
                elif op == "call":
                    for text, _ in rules.get(o["function"],
                                             {"requires": []})["requires"]:
                        add("requires of " + o["function"], o["at"], text,
                            path, before)
                    before.append({"kind": "call", "at": unit.place(o["at"])})
                    g = unit.functions.get(o["function"])
                    if not start or rules.get(o["function"], {}).get(
                            "contract"):
                        continue
                    if not g or g["foreign"] or not g["checked"] or any(
                            o["function"] == x for _, x in chain) or \
                            o["function"] == name:
                        gaps.append({"function": name,
                                     "at": unit.place(o["at"]),
                                     "why": "the call cannot be opened"})
                        continue
                    chain.append((o["at"], o["function"]))
                    region(g["body"], path, before, {})
                    chain.pop()
                elif op == "if":
                    c = values.get(o["args"][0])
                    where = unit.place(c["at"] if c else o["at"])
                    on = []
                    for arm in ("then", "else"):
                        step = "the condition at %s is %s" % (
                            where, "true" if arm == "then" else "false")
                        # What one arm shows, and it alone, is for that arm.
                        inside = list(before)
                        on.append((region(o[arm], path + [step], inside, values),
                                   step,
                                   inside[len(before):]))
                    if not any(x for x, _, _ in on):
                        return False
                    if not all(x for x, _, _ in on):
                        path = path + [s for x, s, _ in on if x]
                    for _, _, more in on:
                        before.extend(more)
                else:
                    for needs in texts(unit, o):
                        add("operation", o["at"], needs, path, before)
            return True

        region(f["body"], [], [], {})
    return duties, gaps


def named(d):
    return (d["function"], tuple(d["byte"]), d["kind"], d["needs"],
            tuple(d.get("through", [])))


def audit(unit, rules, duties, gaps, record, want, start=None):
    """Lays the answers beside the list. `want` is what they must be for."""
    for field, value in want.items():
        if record.get(field) != value:
            return [dict(d, state="rejected", because="the answer is for "
                         "another %s" % field) for d in duties]
    own, more = {}, []
    for a in record["answers"]:
        own.setdefault(named(a), []).append(a)
    states, last = {}, None
    states["opened"] = bool(start)
    if start:                           # what a callee shows for every call
        every = audit(unit, rules, listed(unit, rules)[0], [], record, want)
        for d in every:
            states["every", named(d)] = d["state"]
        known(states, [d for d in every if d["function"] != start])
    while states != last:               # a callee may stand after its caller
        last, states = states, dict(states)
        out = lay(unit, rules, duties, own, states)
    used = set(map(named, duties))
    for name, answers in own.items():
        if not start and name not in used and "through" not in answers[
                0] and answers[0]["kind"] not in ("unsupported",
                                                           "function"):
            more.append({"function": name[0], "kind": name[2],
                         "at": unit.place(name[1]), "needs": name[3],
                         "byte": list(name[1]), "path": [], "premises": [],
                         "state": "rejected",
                         "because": "an answer to no duty of this source"})
    return out + more


def lay(unit, rules, duties, own, states):
    out = []
    for d in duties:
        answers = own.get(named(d), [])
        state, why = "missing", "nobody answered"
        if len(answers) > 1:
            state, why = "rejected", "more than one answer"
        elif answers:
            a = answers[0]
            state, why = judge(unit, rules, d, a, states)
        elif "through" in d:
            at = (d["in"],) + named(d)[1:4] + ((),)
            state = states.get(("every", at), "missing")
            why = "for every call of " + d["in"]
            if state not in ("confirmed", "missing"):
                state, why = "open", "%s for every call, and not asked for " \
                    "this one" % state
        states[d["function"], json.dumps(key(d))] = state
        out.append(dict(d, state=state, because=why))
    known(states, out)
    return out


def known(states, out):
    """What a caller may rest on."""
    for d in out:
        states["any", d["function"], d["kind"], d["at"]] = all(
            x["state"] in ("confirmed", "assumed") for x in out
            if (x["function"], x["kind"], x["at"]) == (
                d["function"], d["kind"], d["at"]))
        if d["kind"] == "ensures":
            states["contract", d["function"], d["needs"]] = all(
                x["state"] in ("confirmed", "assumed") for x in out
                if (x["function"], x["kind"], x["needs"]) == (
                    d["function"], "ensures", d["needs"]))


def judge(unit, rules, d, a, states):
    if a["answer"] == "refuted":
        return "failed", "with " + json.dumps(a["input"])
    if a["answer"] == "by-check":
        # CHECK shows that an operation is safe. It shows no assert and no
        # contract.
        if d["kind"] != "operation":
            return "rejected", "the compiler does not show a duty of this kind"
        return ("confirmed", "by the compiler") if unit.accepted else (
            "rejected", "the compiler refuses this source")
    if a["answer"] not in SOLID + ("conditional",):
        return "open", "%s: %s" % (a["answer"], a.get("because", ""))
    worst, why = "confirmed", ""
    for p in a.get("basis", {}).get("premises", [None]):
        if p is None:
            return "rejected", "the answer does not tell its premises"
        if isinstance(p, list):
            if p[2] and not states.get("opened"):
                # Inside a call that came before. Only --from lists those.
                if ["call", p[2][0], [], ""] not in d["premises"]:
                    return "rejected", "no call at %s before it" % p[2][0]
                worst = "conditional"
                why = "for the runs that pass %s at %s in a call" % (p[0],
                                                                     p[1])
                continue
            n = re.fullmatch("the contract `(.*)` of (.*)", p[0])
            if n and p != key(d):
                # Left out of the list on purpose: its duties are the callee's.
                if states.get(("contract", n[2], n[1])) and ["call", p[1], [],
                                                     ""] in d["premises"]:
                    return "open", "the call at %s does not show what %s " \
                        "requires" % (p[1], n[2])
                return "open", "it rests on %s, which is not confirmed" % p[0]
            if p == key(d) or p not in d["premises"]:
                return "rejected", ("it rests on %s at %s, which does not come "
                                    "before it" % (p[0], p[1]))
            if states.get((d["function"], json.dumps(p))) not in (
                    "confirmed", "assumed"):
                # A run that fails an assert or an operation ends there, so
                # this is shown of each run that comes here. Nothing stops a
                # call whose `requires` does not hold.
                if p[0].startswith("requires of"):
                    return "open", "it rests on an open %s at %s" % (p[0],
                                                                     p[1])
                worst = "conditional"
                why = "for the runs that pass %s at %s" % (p[0], p[1])
            elif worst == "confirmed" and states[
                    d["function"], json.dumps(p)] == "assumed":
                worst, why = "assumed", "by %s at %s" % (p[0], p[1])
        elif p.startswith("requires `") and p[10:-1] in [
                t for t, _ in rules.get(d["function"], {}).get("requires",
                                                               [])]:
            if worst == "confirmed":
                worst, why = "assumed", p
        else:
            m = re.fullmatch("(.*) at (.*), in (.*) for every call", p)
            n = re.fullmatch("the contract `(.*)` of (.*)", p)
            if m and states.get(("any", m[3], m[1], m[2])) or n and (
                    states.get(("contract", n[2], n[1]))):
                continue
            return "open", "it rests on `%s`, which is not confirmed" % p
    gone = a.get("basis", {}).get("no input comes here")
    if gone is not None:
        outside = [p for p in gone if isinstance(p, str)
                   and p.startswith("requires")]
        why = "no input comes here" + (
            ", because of what was assumed: " + "; ".join(outside) if outside
            else ", by the conditions and asserts of the source")
    return worst, why


def main():
    p = argparse.ArgumentParser()
    p.add_argument("source")
    p.add_argument("--compiler", required=True)
    p.add_argument("--rules")
    p.add_argument("--answers")
    p.add_argument("--from", dest="start", metavar="NAME", help="only the "
                   "runs of this function, with each call opened")
    a = p.parse_args()
    unit = ir.Unit(a.compiler, a.source)
    rules = contracts.read(a.rules, unit) if a.rules else {}
    duties, gaps = listed(unit, rules, a.start)
    if a.answers:
        want = {"source": sha(a.source), "compiler": sha(a.compiler),
                "rules": a.rules and sha(a.rules), "usize": unit.head["usize"]}
        with open(a.answers) as f:
            duties = audit(unit, rules, duties, gaps, json.load(f), want,
                           a.start)
    for d in duties:
        print("%s: %s%s [%s, in %s]%s" % (
            d["at"], d["state"] + ": " if a.answers else "", d["needs"],
            d["kind"], d["function"],
            " where " + " and ".join(d["path"]) if d["path"] else ""))
        if d.get("because"):
            print("    " + d["because"])
    for g in gaps:
        print("%s: the list stops short: %s [in %s]" % (g["at"], g["why"],
                                                        g["function"]))
    count = {}
    for d in duties:
        x = d.get("state", "duties")
        count[x] = count.get(x, 0) + 1
    done = bool(a.answers) and not gaps and all(
        d["state"] == "confirmed" for d in duties)
    print("%s: %s; %s" % (
        "ALL CONFIRMED" if done else "NOT FINISHED" if a.answers
        else "NOBODY WAS ASKED YET", ", ".join(
            "%d %s" % (n, k) for k, n in sorted(count.items())) or "no duty",
        "the list stops short at %d places" % len(gaps) if gaps
        else "no duty is left out of the list"))
    return 0 if done else 1


if __name__ == "__main__":
    sys.exit(main())
