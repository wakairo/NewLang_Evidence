#!/usr/bin/env python3
"""Pin a baseline report and compare a fresh check without assuming proof reuse."""
import argparse
import hashlib
import json
from pathlib import Path


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def rows(report, identical):
    functions = report["functions"]
    dependencies = {name: set() for name in functions}
    boundary = set()
    for key, premise in report["premises"].items():
        if premise["status"] in {"author", "external", "unknown"}:
            dependencies.setdefault(premise["function"], set()).add(key)
            if premise["kind"] == "unchecked extern(c)":
                boundary.add(key)
    seen_boundary = set()
    for item in report["items"]:
        if item["function"] in functions:
            terms = set(item["premises"]) & boundary
            dependencies[item["function"]].update(terms)
            seen_boundary.update(terms)
    for name in functions:
        dependencies[name].update(boundary - seen_boundary)
    pending = True
    while pending:
        pending = False
        for name, function in functions.items():
            inherited = set().union(*(dependencies.get(callee, set()) for callee in function["calls"]))
            if not inherited <= dependencies[name]:
                dependencies[name].update(inherited)
                pending = True
    result = []
    for item in report["items"]:
        terms = sorted(set(dependencies.get(item["function"], ())) | set(item["also_under"]))
        status = item["status"]
        if not report["subject"]["accepted"] or report["unknown"]:
            outcome = "unknown"
        elif status == "static" and terms:
            outcome = "review_external_or_author_dependency"
        elif status == "static":
            outcome = "same_scope" if identical else "fresh_check_not_preserved_basis"
        elif status in {"outside", "unknown"}:
            outcome = status
        else:
            outcome = "review_" + status
        result.append({"function": item["function"], "line": item["line"],
                       "item": item["about"], "outcome": outcome, "conditions": terms})
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("pin", "compare"))
    for name in ("source", "compiler", "spec", "errata", "contract", "report", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--commit", required=True)
    parser.add_argument("--contracts", choices=("check", "assume"), required=True)
    parser.add_argument("--base-pin", type=Path)
    parser.add_argument("--base-report", type=Path)
    args = parser.parse_args()
    try:
        report = json.loads(args.report.read_text())
        subject = report["subject"]
        scope = {name: digest(getattr(args, name))
                 for name in ("source", "compiler", "spec", "errata", "contract")}
        tool = Path(__file__).resolve().parent
        generator_files = [tool / "assurance.py", *sorted((tool.parent / "b2596_uses").glob("*.py"))]
        generator = {str(path.relative_to(tool.parent)): digest(path) for path in generator_files}
        scope.update(commit=args.commit, contracts=args.contracts,
                     report_tool=subject["tool_sha256"], scope_tool=digest(__file__), generator=generator,
                     check_options=["--errors=some", "--check", "--audit-summaries", "--emit-c-library"])
        declared = (subject["sha256"], subject["compiler"]["sha256"],
                    subject["compiler"]["commit"], subject["promises_of_c_sha256"],
                    subject["contracts"])
        observed = tuple(scope[key] for key in ("source", "compiler", "commit", "contract", "contracts"))
        if report["format"] != "pank-assurance/0" or declared != observed:
            raise ValueError("report scope differs from the supplied inputs")
        if args.action == "pin":
            result = {"format": "assurance-scope/1", "scope": scope, "report": digest(args.report)}
        else:
            if not args.base_pin or not args.base_report:
                raise ValueError("baseline pin and original report are required")
            base = json.loads(args.base_pin.read_text())
            if (base["format"] != "assurance-scope/1" or base["report"] != digest(args.base_report)
                    or base["scope"].keys() != scope.keys()):
                raise ValueError("baseline record differs from the frozen report")
            original = json.loads(args.base_report.read_text())
            changes = sorted(key for key in scope if base["scope"][key] != scope[key])
            if changes and subject.get("base_sha256") != base["scope"]["source"]:
                raise ValueError("current report does not name the frozen baseline source")
            if not changes and digest(args.report) != base["report"]:
                raise ValueError("reuse requires the exact frozen report")
            result = {"status": "evaluated", "scope": scope, "changed_inputs": changes,
                      "before": rows(original, True), "after": rows(report, not changes)}
        exit_code = 0
    except (ValueError, KeyError, TypeError, OSError) as error:
        result = {"status": "unknown", "reason": str(error), "after": []}
        exit_code = 2
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
