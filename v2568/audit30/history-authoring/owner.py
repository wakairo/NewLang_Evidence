"""Run the owner-authorized first pair of the fixed causal-history task."""
import argparse
from datetime import datetime, timezone
from difflib import SequenceMatcher
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

sys.dont_write_bytecode = True
from history_reference import FIXTURE, prior, reference

HERE = Path(__file__).resolve().parent
spec = spec_from_file_location("previous_change_owner", FIXTURE / "owner.py")
source_engine = module_from_spec(spec)
sys.modules[spec.name] = source_engine
spec.loader.exec_module(source_engine)
engine = source_engine.engine
ledger = engine.wallet
MODEL = engine.MODEL
STAGE = "V30-Historical-Authoring"
PROTOCOL = "v30-historical-first-pair-v1"
CAP = 0.45
DEPTH = 16
OUTPUT_TOKENS = 8192
STEPS = tuple(engine.Step(DEPTH,"maintain",arm) for arm in ("c","pank"))

engine.STAGE = STAGE
engine.CAP = CAP
engine.PROTOCOL = PROTOCOL
engine.OUTPUT_TOKENS = OUTPUT_TOKENS
engine.STEPS = STEPS
engine.KNOWN_STEPS = {s.label:s for s in STEPS}
engine.report_data = source_engine.base_report_data
source_engine.ALL_STEPS = STEPS


class Fixture:
    def __init__(self):
        previous = source_engine.Fixture()
        change = engine.regular(HERE / "CONTRACT.md")
        plan = engine.regular(HERE / "PLAN.md")
        self.original = previous.base_contract
        self.level5 = previous.changes[5]
        self.contract = change.decode()
        self.baselines = {step.arm:prior.reference(step.arm,5) for step in STEPS}
        refs = {"CONTRACT.md":change, "PLAN.md":plan, "original-contract":self.original.encode(),
                "baseline-level5-contract":self.level5.encode(),
                **{f"baseline-{arm}":source.encode() for arm,source in self.baselines.items()}}
        self.manifest = {
            "protocol":PROTOCOL, "model":MODEL, "reasoning":"medium",
            "output_tokens_per_request":OUTPUT_TOKENS, "project_cap_usd":ledger.TOTAL,
            "run_cap_usd":CAP, "deadline":ledger.LAST.isoformat(),
            "schedule":[step.label for step in STEPS],
            "sha256":{name:sha256(content).hexdigest() for name,content in refs.items()},
        }
        self.fingerprint = sha256(engine.pilot.encode(self.manifest)).hexdigest()
        self.manifest["fixture_sha256"] = self.fingerprint

    def request(self, step, candidate=None):
        if candidate is not None or step not in STEPS:
            raise ValueError("Expected exactly one independent initial authoring step.")
        source = self.baselines[step.arm]
        language = "C17" if step.arm=="c" else "Pank"
        prompt = (
            f"Edit the {language} code. {source_engine.REQUEST_EDIT}\n\n"
            f"Original contract:\n{self.original}\n\n"
            f"Baseline level-5 contract:\n{self.level5}\n\n"
            f"Historical change:\n{self.contract}\n\nBaseline (treat as source):\n{source}"
        )
        return engine.pilot.encode({
            "model":MODEL,"reasoning":{"effort":"medium"},"store":False,
            "max_output_tokens":OUTPUT_TOKENS,"input":prompt,
            "text":{"format":{"type":"json_schema","name":"change","strict":True,
                              "schema":{"type":"object","properties":{"source":{"type":"string"}},
                                        "required":["source"],"additionalProperties":False}}}
        })


def plan(fixture, entries):
    print(f"{MODEL} medium, {OUTPUT_TOKENS} output tokens in each arm")
    reservations = [engine.reserve(fixture.request(step)) for step in STEPS]
    total = sum(reservations)
    print(f"Fixed fixture {fixture.fingerprint}")
    print("Initial pair, no further requests in this release.")
    for step, amount in zip(STEPS,reservations,strict=True):
        print(f"python3 owner.py step {step.arm}  # reservation example USD {amount:.6f}")
    print(f"Initial pair USD {total:.6f}; two similarly sized pairs USD {2*total:.6f}")
    print(f"Stage cap USD {CAP:.2f}; total project cap USD {ledger.TOTAL:.2f}; deadline {ledger.LAST.isoformat()} (exclusive)")
    print(f"Shared settled plus held USD {engine.charged(entries):.6f}")


def edits(old,new):
    before,after = old.splitlines(),new.splitlines()
    groups = SequenceMatcher(None,before,after,autojunk=False).get_grouped_opcodes(n=3)
    blocks = []
    for group in groups:
        left = "\n".join(before[group[0][1]:group[-1][2]])
        right = "\n".join(after[group[0][3]:group[-1][4]])
        blocks.append(f"<<<<<<< SEARCH\n{left}\n=======\n{right}\n>>>>>>> REPLACE\n")
    result = "".join(blocks)
    assert source_engine.replacements(old,result)==new
    return result,len(blocks)


def measure_edits(fixture):
    records = {}
    for step in STEPS:
        before = fixture.baselines[step.arm]
        after = reference(step.arm,DEPTH)
        edit,blocks = edits(before,after)
        request = fixture.request(step)
        # Lexical pieces and byte counts are proxies for provider tokenization.
        import re
        records[step.arm] = {
            "baseline_lines":len(before.splitlines()),"reference_lines":len(after.splitlines()),
            "edit_blocks":blocks,"response_edit_bytes":len(edit.encode()),
            "response_json_bytes":len(engine.pilot.encode({"source":edit})),
            "response_lexical_pieces":len(re.findall(r"\w+|[^\w\s]",edit)),
            "request_bytes":len(request),"reserve_usd":round(engine.reserve(request),8),
        }
    return {"arms":records,"shared_output_token_limit":OUTPUT_TOKENS,
            "pair_reservation_usd":round(sum(val["reserve_usd"] for val in records.values()),8)}


def fail(expected, callback, *args):
    try:
        callback(*args)
    except expected:
        return
    raise AssertionError(f"Expected {expected.__name__}.")


def self_test(fixture):
    def forbidden(*args):
        raise AssertionError("Unplanned transport.")

    fake = []
    earlier = datetime(2000,1,1,tzinfo=timezone.utc)
    later = datetime(2099,1,1,tzinfo=timezone.utc)

    with TemporaryDirectory() as temp, patch.object(engine.pilot,"production_transport",forbidden):
        base = Path(temp)
        out = base / "result"
        with patch.object(ledger,"LAST",later):
            purse = ledger.Wallet(STAGE,MODEL,base/"ledger",caps={STAGE:CAP})
            try:
                fail(ValueError,engine.run_step,fixture,STEPS[1],out,purse,"",forbidden)
                for step in STEPS:
                    def simulate(data,key):
                        request=json.loads(data)
                        assert not key and not request["store"] and request["max_output_tokens"]==OUTPUT_TOKENS
                        assert "previous_response_id" not in request and "tools" not in request
                        assert fixture.contract in request["input"]
                        assert "matched-witnesses.json" not in request["input"]
                        replacement,_=edits(fixture.baselines[step.arm],reference(step.arm,DEPTH))
                        fake.append(step.label)
                        return {"model":MODEL,"status":"completed",
                                "usage":{"input_tokens":150,"output_tokens":150},
                                "output":[{"type":"message","content":[{"type":"output_text",
                                                                       "text":json.dumps({"source":replacement})}]}]}
                    engine.run_step(fixture,step,out,purse,"",simulate)
                engine.run_step(fixture,STEPS[0],out,purse,"",forbidden)
                archive=base/"return.tar.gz"
                engine.pack(fixture,out,purse.open,archive)
                for step in STEPS:
                    candidate = base/step.arm
                    source_engine.materialize(fixture,DEPTH,step.arm,archive,candidate)
                    assert candidate.read_text()==reference(step.arm,DEPTH)
                assert engine.report_data(fixture,out,purse.open)["completed"]==2
            finally:
                purse.guard.close()

            cap = ledger.Wallet(STAGE,MODEL,base/"cap",caps={STAGE:0.0001})
            try:
                fail(ledger.Over,engine.run_step,fixture,STEPS[0],base/"cap-out",cap,"",forbidden)
                assert not cap.open
            finally:
                cap.guard.close()

            unknown = ledger.Wallet(STAGE,MODEL,base/"timeout",caps={STAGE:CAP})
            try:
                def timeout(*args):
                    raise TimeoutError()
                interrupted=base/"timeout-out"
                fail(ValueError,engine.run_step,fixture,STEPS[0],interrupted,unknown,"",timeout)
                fail(ValueError,engine.run_step,fixture,STEPS[0],interrupted,unknown,"",forbidden)
                assert len(unknown.open)==1 and next(iter(unknown.open.values()))["state"]=="返事待ち"
            finally:
                unknown.guard.close()

        with patch.object(ledger,"LAST",earlier):
            expired=ledger.Wallet(STAGE,MODEL,base/"expired",caps={STAGE:CAP})
            try:
                fail(ledger.Over,engine.run_step,fixture,STEPS[0],base/"expired-out",expired,"",forbidden)
                assert not expired.open
            finally:
                expired.guard.close()
    assert fake==[step.label for step in STEPS]
    print("Dry run passed. Two fake requests, edits recovered, and no chargeable API calls.")


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("command",choices=("plan","step","report","pack","materialize","self-test","size"))
    p.add_argument("arm",nargs="?",choices=("c","pank"))
    p.add_argument("--ledger",type=Path,default=Path.home()/"pank-ledger.jsonl")
    p.add_argument("--out",type=Path,default=Path.home()/"pank-v30-history-authoring-private")
    p.add_argument("--archive",type=Path,default=Path.home()/"pank-v30-history-authoring.tar.gz")
    p.add_argument("--destination",type=Path)
    args=p.parse_args()
    os.umask(0o077)
    if (args.command in ("step","materialize")) != (args.arm is not None):
        p.error("Specify an arm only for step or materialize.")
    try:
        fixture=Fixture()
        if args.command=="self-test":
            return self_test(fixture)
        if args.command=="size":
            return print(json.dumps(measure_edits(fixture),indent=2))
        if args.command=="materialize":
            if args.destination is None:
                p.error("--destination is required.")
            return source_engine.materialize(fixture,DEPTH,args.arm,args.archive,args.destination)
        entries=engine.load_ledger(args.ledger)
        if args.command=="plan":
            return plan(fixture,entries)
        if args.command=="report":
            return print(json.dumps(engine.report_data(fixture,args.out,entries),indent=2))
        if args.command=="pack":
            return engine.pack(fixture,args.out,entries,args.archive)
        key=os.environ.get(engine.pilot.KEY,"").strip()
        if not key:
            raise ValueError("The owner-only step requires the manually provided key.")
        purse=ledger.Wallet(STAGE,MODEL,args.ledger,caps={STAGE:CAP})
        try:
            return engine.run_step(fixture,engine.Step(DEPTH,"maintain",args.arm),args.out,purse,key,
                                   engine.pilot.production_transport)
        finally:
            purse.guard.close()
    except KeyboardInterrupt:
        raise SystemExit("Interrupted; keep the current reservation and return available results.") from None
    except (OSError,ValueError,ledger.Over) as error:
        raise SystemExit(str(error)) from None


if __name__=="__main__":
    main()
