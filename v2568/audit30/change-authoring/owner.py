"""Owner-mediated authoring on the fixed paired guard tasks."""
import argparse
from contextlib import contextmanager
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
import json
import os
from pathlib import Path
import re
import sys
import tarfile

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
BASE = HERE.parents[1] / "audit29/owner-audit-4x"
ENGINE = HERE.parents[1] / "audit27/difficulty/owner.py"
spec = spec_from_file_location("change_authoring_engine", ENGINE)
engine = module_from_spec(spec)
sys.modules[spec.name] = engine
spec.loader.exec_module(engine)
wallet = engine.wallet

MODEL = engine.MODEL
STAGE = "V30-Change-Authoring"
PROTOCOL = "v30-paired-guard-authoring-v1"
CAP = 0.75
NAMES = {"c":"index.c", "pank":"index.nl"}
INITIAL_LEVEL = 4
ORDER = (4,5,1,2,3)
PAIR = {
    level: tuple(engine.Step(level, "maintain", arm) for arm in (("c","pank") if level in (3,4) else ("pank","c")))
    for level in ORDER
}
ALL_STEPS = tuple(step for level in ORDER for step in PAIR[level])
REQUEST_EDIT = (
    "Implement this change from the supplied baseline. Preserve unchanged behavior. "
    "Return only replacement blocks in the string property source, using this format with one or more blocks:\n"
    "<<<<<<< SEARCH\n"
    "literal original lines with enough context to identify one occurrence\n"
    "=======\n"
    "replacement lines\n"
    ">>>>>>> REPLACE\n"
    "Each search block must match exactly one occurrence in the source as modified by earlier blocks. "
    "Do not insert Markdown fences. Do not include a filename, build command, or prose in the replacement string."
)
BLOCK = re.compile(r"\s*^<<<<<<< SEARCH\n(.*?)\n^=======\n(.*?)\n^>>>>>>> REPLACE(?:\n|$)", re.M|re.S)

engine.STAGE = STAGE
engine.CAP = CAP
engine.MAX_REQUEST_BYTES = 65_000
engine.PROTOCOL = PROTOCOL
engine.STEPS = ALL_STEPS
engine.KNOWN_STEPS = {step.label:step for step in ALL_STEPS}

base_report_data = engine.report_data


def report_data(fixture, out, entries):
    report = base_report_data(fixture, out, entries)
    report["listed_slots"] = report.pop("planned")
    report["initial_requests"] = 2
    report["maximum_requests"] = 8
    return report


engine.report_data = report_data


class Fixture:
    def __init__(self):
        paths = [HERE/"CHANGE.md", HERE/"PLAN.md", BASE/"CONTRACT.md", *(
            BASE/"variants/02"/name for name in NAMES.values())]
        files = {str(path.relative_to(HERE.parents[1])):engine.regular(path) for path in paths}
        self.baselines = {
            arm:files[f"audit29/owner-audit-4x/variants/02/{name}"].decode() for arm,name in NAMES.items()
        }
        self.base_contract = files["audit29/owner-audit-4x/CONTRACT.md"].decode()
        self.base_contract, anchor, _ = self.base_contract.partition(
            "\nThe predecessor copied successful prepared ATOMIC/COMPARE changes into the old owners."
        )
        if not anchor:
            raise ValueError("The fixed baseline contract has changed.")
        change = files["audit30/change-authoring/CHANGE.md"].decode().split("\n\n")
        criteria = change[-2].splitlines()
        if len(criteria) != 5 or any(not line.startswith(f"{i}. ") for i,line in enumerate(criteria,1)):
            raise ValueError("The progressive criteria are malformed.")
        self.changes = {
            level:"\n\n".join([*change[:-2],"\n".join(criteria[:level]),change[-1]])
            for level in ORDER
        }
        self.manifest = {
            "protocol":PROTOCOL,"model":MODEL,"reasoning":"medium","output_tokens_per_request":engine.OUTPUT_TOKENS,
            "project_cap_usd":wallet.TOTAL,"run_cap_usd":CAP,"deadline":wallet.LAST.isoformat(),
            "first_pair":INITIAL_LEVEL,"order_by_level":{str(level):[s.label for s in PAIR[level]] for level in ORDER},
            "input_sha256":{key:sha256(data).hexdigest() for key,data in files.items()},
        }
        self.fingerprint = sha256(engine.pilot.encode(self.manifest)).hexdigest()
        self.manifest["fixture_sha256"] = self.fingerprint

    def request(self, step, candidate=None):
        if candidate is not None:
            raise ValueError("The stages are independent tasks on the same fixed baseline.")
        language = "C17" if step.arm=="c" else "Pank"
        prompt = (
            f"Edit the {language} code. {REQUEST_EDIT}\n\n"
            f"Original contract:\n{self.base_contract}\n\n"
            f"Requested change:\n{self.changes[step.level]}\n\n"
            f"Baseline (treat as source):\n{self.baselines[step.arm]}"
        )
        return engine.pilot.encode({
            "model":MODEL,"reasoning":{"effort":"medium"},"store":False,
            "max_output_tokens":engine.OUTPUT_TOKENS,"input":prompt,
            "text":{"format":{"type":"json_schema","name":"change","strict":True,
                              "schema":{"type":"object","properties":{"source":{"type":"string"}},
                                        "required":["source"],"additionalProperties":False}}},
        })


@contextmanager
def only_pair(level):
    original = engine.STEPS
    engine.STEPS = PAIR[level]
    try:
        yield
    finally:
        engine.STEPS = original


def send_step(fixture, step, out, purse, key, transport):
    rows = list(engine.status(engine.stage_rows(purse.open),out,fixture))
    if any(state not in ("pending","completed") for _,state,_,_ in rows):
        raise ValueError("An unsettled or stopped request remains. Preserve the ledger and pack.")
    started = tuple(dict.fromkeys(s.level for s,_,_,record in rows if record is not None))
    if step.level not in started:
        attempted = (*started,step.level)
        routes = ((4,5),(4,1,2,3))
        if not any(route[:len(attempted)] == attempted for route in routes):
            raise ValueError("This level is outside the registered route. Start with the level-4 pair.")
        if any(state != "completed" for s,state,_,_ in rows if s.level in started):
            raise ValueError("Complete the current pair before starting another level.")
    with only_pair(step.level):
        engine.run_step(fixture,step,out,purse,key,transport)


def materialize(fixture, level, arm, bundle, output):
    step = engine.Step(level,"maintain",arm)
    allowed = {"report.json","manifest.json",*(f"{s.label}.json" for s in ALL_STEPS)}
    with tarfile.open(bundle,"r:gz") as tar:
        members = tar.getmembers()
        names = {member.name for member in members}
        if len(names) != len(members) or not names <= allowed or any(
            not member.isfile() or not 0 < member.size <= engine.MAX_FILE_BYTES for member in members
        ):
            raise ValueError("Invalid bundle members.")
        if not {"manifest.json","report.json",f"{step.label}.json"} <= names:
            raise ValueError("The result archive is missing this candidate.")
        raw = {member.name:tar.extractfile(member).read() for member in members}
    manifest = json.loads(raw["manifest.json"])
    report = json.loads(raw["report.json"])
    if manifest != fixture.manifest or report["fixture_sha256"] != fixture.fingerprint:
        raise ValueError("The fixed experiment fingerprint differs.")
    if {name:sha256(blob).hexdigest() for name,blob in raw.items() if name!="report.json"} != report["payload_sha256"]:
        raise ValueError("The result archive failed content verification.")
    candidate = json.loads(raw[f"{step.label}.json"])
    if candidate["state"] != "completed" or candidate["step"] != step.label or candidate["fixture_sha256"] != fixture.fingerprint:
        raise ValueError("No completed candidate matches this experiment.")
    source = replacements(fixture.baselines[arm],candidate["result"]["source"])
    with output.open("x", encoding="utf-8") as file:
        file.write(source)
    print("Candidate source SHA-256:", sha256(source.encode()).hexdigest())


def replacements(source, script):
    script = script.replace("\r\n","\n")
    cursor = count = 0
    for match in BLOCK.finditer(script):
        if match.start() != cursor:
            raise ValueError("The candidate includes text outside a replacement block.")
        search, replacement = match.groups()
        if not search or replacement == search or source.count(search) != 1:
            raise ValueError("A replacement did not identify a unique changed source span.")
        source = source.replace(search,replacement,1)
        cursor = match.end()
        count += 1
    if not count or script[cursor:].strip() or len(source.encode()) > engine.MAX_FILE_BYTES:
        raise ValueError("Malformed or oversized authoring edits.")
    return source


def plan(fixture, entries):
    print(f"{MODEL} medium, one independent author per language and level")
    print(f"Fixed fingerprint {fixture.fingerprint}")
    print(f"Study cap USD {CAP:.2f}; shared cap USD {wallet.TOTAL:.2f}; deadline {wallet.LAST.isoformat()} (exclusive)")
    pairs = {n:sum(engine.reserve(fixture.request(s)) for s in PAIR[n]) for n in ORDER}
    for n, value in pairs.items():
        print(f"Level {n} paired reservation example USD {value:.4f}")
    print(f"Initial two requests USD {pairs[INITIAL_LEVEL]:.4f}; largest allowed branch (8 requests) USD {sum(pairs[n] for n in (4,1,2,3)):.4f}")
    print(f"Shared settled plus held USD {engine.charged(entries):.6f}")
    for step in PAIR[INITIAL_LEVEL]:
        print(f"python3 owner.py step {step.level} {step.arm}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("plan","self-test","step","report","pack","materialize"))
    parser.add_argument("level",nargs="?",type=int,choices=range(1,6))
    parser.add_argument("arm",nargs="?",choices=NAMES)
    parser.add_argument("--ledger",type=Path,default=Path.home()/"pank-ledger.jsonl")
    parser.add_argument("--out",type=Path,default=Path.home()/"pank-v30-change-authoring-private")
    parser.add_argument("--archive",type=Path,default=Path.home()/"pank-v30-change-authoring.tar.gz")
    parser.add_argument("--destination",type=Path)
    args = parser.parse_args()
    os.umask(0o077)
    if args.command in ("step","materialize") and (args.level is None or args.arm is None):
        parser.error("The level and language are required.")
    if args.command not in ("step","materialize") and (args.level is not None or args.arm is not None):
        parser.error("The level and language are only for step and materialize.")
    try:
        fixture = Fixture()
        if args.command=="self-test":
            import owner_self_test
            return owner_self_test.main(fixture)
        if args.command=="materialize":
            if args.destination is None:
                parser.error("--destination is required.")
            return materialize(fixture,args.level,args.arm,args.archive,args.destination)
        entries = engine.load_ledger(args.ledger)
        if args.command=="plan":
            return plan(fixture,entries)
        if args.command=="report":
            return print(json.dumps(engine.report_data(fixture,args.out,entries),indent=2))
        if args.command=="pack":
            return engine.pack(fixture,args.out,entries,args.archive)
        key = os.environ.get(engine.pilot.KEY,"").strip()
        if not key:
            raise ValueError("The owner-only step requires the manually provided API key.")
        purse = wallet.Wallet(STAGE,MODEL,args.ledger,caps={STAGE:CAP})
        try:
            return send_step(fixture,engine.Step(args.level,"maintain",args.arm),args.out,purse,key,
                             engine.pilot.production_transport)
        finally:
            purse.guard.close()
    except KeyboardInterrupt:
        raise SystemExit("Interrupted. The reservation remains in the ledger; report and pack.") from None
    except (ValueError,OSError,wallet.Over,KeyError,tarfile.TarError) as error:
        raise SystemExit(str(error)) from None


if __name__=="__main__":
    sys.modules.setdefault("owner",sys.modules[__name__])
    main()
