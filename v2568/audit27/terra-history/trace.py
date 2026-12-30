"""Recover exact written port snapshots from saved tool actions without running them."""
from pathlib import Path
import argparse
import collections
import hashlib
import json
import re
import tarfile
import zipfile

CARD_SHA256 = "717b0cb1da8d00de3f3fbd9c5afc169910cc853fe127ad595ef04546b5013ae4"


def source_only(s):
    return re.sub(r'/\*.*?\*/|//[^\n]*|"(?:[^"\\]|\\.)*"', " ", s, flags=re.S)

def definitions(s):
    for m in re.finditer(r"\bfn\s+(\w+)\s*\(([^{}]*)\)\s*->\s*([^\n{]+)\{", s):
        pos, level = m.end(), 1
        while pos < len(s) and level:
            level += (s[pos] == "{") - (s[pos] == "}")
            pos += 1
        if not level:
            yield m[1],m[2],m[3].strip(),s[m.end():pos-1]

def inspect(text):
    code=source_only(text)
    identifiers=re.findall(r"\b[A-Za-z_]\w*\b",code.lower())
    hash_terms=sum(any(word in token for word in ("hash", "bucket", "fnv", "murmur", "siphash", "robinhood")) for token in identifiers)
    sort_terms=sum(bool(re.search(r"(?:^|_)(?:sort|sorted|qsort|quicksort|mergesort|heapsort|binary_search|bsearch)(?:_|$)",token)) for token in identifiers)
    probe_terms=sum(bool(re.search(r"(?:^|_)(?:probe|probing|midpoint|mid|pivot)(?:_|$)",token)) for token in identifiers)
    funcs=list(definitions(code))
    equal_loops=[]
    for name,args,result,body in funcs:
        if (result=="bool" and bool(re.search(r"\bloop\s*\(",body))
                and len(re.findall(r"\bread\s*\(",body))>=2
                and len(re.findall(r"\belement\s*\(",body))>=2
                and re.search(r"(?:==|!=)",body)):
            equal_loops.append(name)
    callers={}
    for cmp in equal_loops:
        caller_shapes=[]
        for name,args,result,body in funcs:
            if not re.search(r"\b"+re.escape(cmp)+r"\s*\(",body):
                continue
            caller_shapes.append({"call":name,"loops":len(re.findall(r"\bloop\s*\(",body)),
                                  "zero_init":len(re.findall(r"\bloop\s*\(\s*\w+\s*=\s*usize\(0\)",body)),
                                  "one_increment":len(re.findall(r"\+\s*usize\(1\)",body))})
        callers[cmp]=caller_shapes
    return {"hash": hash_terms, "sort": sort_terms, "probe": probe_terms,
            "equal_loop": equal_loops, "callers": callers}


def replay(row):
    versions = [""]
    compile_status=[]
    compiles=iter(row["compiles"])
    by_event=collections.Counter()
    rejected_edit=0
    tool_index=0
    for entry in row["log"]:
        calls=[x for x in entry.get("output",[]) if x.get("type")=="function_call"]
        outputs=entry.get("results",[])
        assert len(calls)==len(outputs), (len(calls),len(outputs))
        if not calls and entry.get("status")!="incomplete":
            tool_index+=1
            comp=next(compiles)
            assert comp["code"]==versions[-1] and comp["by"]=="check"
            compile_status.append((len(versions)-1,tool_index, comp))
            by_event["gate"]+=1
        for call,message in zip(calls,outputs):
            tool_index+=1
            name=call["name"]
            if name in ("check","try"):
                comp=next(compiles)
                assert comp["code"]==versions[-1] and comp["by"]==name
                compile_status.append((len(versions)-1,tool_index, comp))
                by_event[name]+=1
            if name not in ("write","replace"):
                continue
            args=json.loads(call["arguments"])
            if args.get("file")!="port.nl":
                continue
            old=versions[-1]
            if name=="write":
                new=args["text"]
                assert message=="written"
            else:
                if old.count(args["old"])!=1:
                    assert message!="replaced"
                    rejected_edit+=1
                    continue
                assert message=="replaced"
                new=old.replace(args["old"],args["new"])
            versions.append(new)
            by_event[name]+=1
    assert next(compiles,None) is None
    assert versions[-1]==row["files"]["port.nl"]
    return versions,compile_status,by_event,rejected_edit

def summarize(row):
    versions, compiles, actions, rejected_edits = replay(row)
    cases = [inspect(text) for text in versions]
    final_comparators = cases[-1]["equal_loop"]
    assert len(final_comparators) == 1
    comparator, = final_comparators
    same_scan = [
        comparator in case["equal_loop"] and any(caller["loops"] for caller in case["callers"][comparator])
        for case in cases
    ]
    discovered = next(i for i, present in enumerate(same_scan) if present)
    assert all(same_scan[discovered:])
    return {
        "successful_source_edits": len(versions) - 1,
        "distinct_nonempty_snapshots": len(set(versions[1:])),
        "replacements_that_did_not_apply": rejected_edits,
        "checks_and_tries": len(compiles),
        "compiler_refusals": sum(comp["refused"] for _, _, comp in compiles),
        "source_edit_of_first_matching_scan_shape": discovered,
        "alternative_identifier_signals": {
            feature: sum(bool(case[feature]) for case in cases) for feature in ("hash", "sort", "probe")
        },
        "timeline": [
            {"recorded_write_index": write_index, "tool_event": tool_index, "compiler_refused": compile["refused"],
             "scan_shape_already_present": same_scan[write_index], "diagnostic_codes": compile["codes"]}
            for write_index, tool_index, compile in compiles
        ],
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("archive", type=Path, help="private owner-provided Terra Pank archive")
    p.add_argument("deck", type=Path, help="private owner-provided cards-d.zip")
    a = p.parse_args()
    with a.deck.open("rb") as stream:
        assert hashlib.file_digest(stream, "sha256").hexdigest() == CARD_SHA256
    result = {}
    with zipfile.ZipFile(a.deck) as cards, tarfile.open(a.archive) as file:
        names = cards.read("draw.txt").decode().split()
        rows = [
            json.load(file.extractfile(m)) for m in file.getmembers()
            if m.isfile() and re.fullmatch(r"[A-Za-z0-9_-]+\.[123]\.json", m.name)
        ]
        assert len(rows) == 12
        chosen = sorted(
            (r for r in rows if r["grade"]["kinds"].get("time/large")),
            key=lambda r: (names.index(r["card"]), r["repeat"]),
        )
        assert len(chosen) == 2
        for label, row in zip(("X", "Y"), chosen):
            member = file.getmember(f"{row['card']}.{row['repeat']}/author/port.nl")
            assert member.isfile() and file.extractfile(member).read().decode() == row["files"]["port.nl"]
            result[label] = summarize(row)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
