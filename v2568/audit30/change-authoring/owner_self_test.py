"""Run the fixed routes with fake responses, then unpack and materialize locally."""
from datetime import datetime, timezone
from difflib import SequenceMatcher
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import owner
from reference import reference


def blocks(old,new):
    a,b = old.splitlines(),new.splitlines()
    groups = SequenceMatcher(None,a,b,autojunk=False).get_grouped_opcodes(n=4)
    output = []
    for group in groups:
        old_span = "\n".join(a[group[0][1]:group[-1][2]])
        new_span = "\n".join(b[group[0][3]:group[-1][4]])
        output.append(f"<<<<<<< SEARCH\n{old_span}\n=======\n{new_span}\n>>>>>>> REPLACE\n")
    out = "".join(output)
    assert owner.replacements(old,out) == new
    return out


def fails(expected, function, *args):
    try:
        function(*args)
    except expected:
        return
    raise AssertionError(f"Expected {expected.__name__}.")


def wallet_at(path,cap=owner.CAP):
    return owner.wallet.Wallet(owner.STAGE,owner.MODEL,path,caps={owner.STAGE:cap})


def forbidden(*args):
    raise AssertionError("The self-test attempted an unexpected transport.")


def main(fixture):
    engine=owner.engine
    records = []
    past = datetime(2000,1,1,tzinfo=timezone.utc)
    future = datetime(2099,1,1,tzinfo=timezone.utc)
    with TemporaryDirectory() as temp, patch.object(engine.pilot,"production_transport",forbidden):
        place=Path(temp)
        for route in ((4,1,2,3),(4,5)):
            destination=place/f"route-{route[1]}"
            archive=destination.with_suffix(".tar.gz")
            with patch.object(owner.wallet,"LAST",future):
                purse=wallet_at(place/f"ledger-{route[1]}")
                try:
                    fails(ValueError,owner.send_step,fixture,owner.PAIR[1][0],destination,purse,"",forbidden)
                    fails(ValueError,owner.send_step,fixture,owner.PAIR[4][1],destination,purse,"",forbidden)
                    for level in route:
                        for step in owner.PAIR[level]:
                            def simulated(data,key):
                                request=json.loads(data)
                                assert not key and not request["store"]
                                assert all(k not in request for k in ("previous_response_id","tools"))
                                prompt=request["input"]
                                assert fixture.baselines[step.arm] in prompt
                                assert fixture.changes[step.level] in prompt
                                assert "guard_oracle" not in prompt and "reference.py" not in prompt
                                assert prompt.count("same tag and value as in pre-frame A") == int(step.level>=4)
                                script=blocks(fixture.baselines[step.arm],reference(step.arm,step.level))
                                records.append(step)
                                return {"model":owner.MODEL,"status":"completed",
                                        "usage":{"input_tokens":130,"output_tokens":100},
                                        "output":[{"type":"message","content":[{"type":"output_text",
                                                    "text":json.dumps({"source":script})}]}]}
                            owner.send_step(fixture,step,destination,purse,"",simulated)
                            if level==4 and step.arm=="c":
                                fails(ValueError,owner.send_step,fixture,owner.PAIR[5][0],destination,purse,"",forbidden)
                    forbidden_level=5 if route[1]==1 else 1
                    fails(ValueError,owner.send_step,fixture,owner.PAIR[forbidden_level][0],destination,purse,"",forbidden)
                    owner.send_step(fixture,owner.PAIR[4][0],destination,purse,"",forbidden)
                    engine.pack(fixture,destination,purse.open,archive)
                    for step in (step for level in route for step in owner.PAIR[level]):
                        source=place/f"materialized-{route[1]}-{step.label}"
                        owner.materialize(fixture,step.level,step.arm,archive,source)
                        assert source.read_text()==reference(step.arm,step.level)
                    assert engine.report_data(fixture,destination,purse.open)["completed"]==2*len(route)
                finally:
                    purse.guard.close()

        fails(ValueError,owner.replacements,"x and x","<<<<<<< SEARCH\nx\n=======\ny\n>>>>>>> REPLACE\n")
        fails(ValueError,owner.replacements,"x","prose\n<<<<<<< SEARCH\nx\n=======\ny\n>>>>>>> REPLACE\n")
        assert owner.replacements("x\nx suffix","<<<<<<< SEARCH\nx suffix\n=======\ny\n>>>>>>> REPLACE\n")=="x\ny"
        initial=owner.PAIR[4][0]
        with patch.object(owner.wallet,"LAST",future):
            purse=wallet_at(place/"low-cap",0.00001)
            try:
                fails(owner.wallet.Over,owner.send_step,fixture,initial,place/"low-out",purse,"",forbidden)
                assert not purse.open
            finally:
                purse.guard.close()
            purse=wallet_at(place/"timeout")
            try:
                def timeout(*args):
                    raise TimeoutError()
                fails(ValueError,owner.send_step,fixture,initial,place/"timeout-out",purse,"",timeout)
                fails(ValueError,owner.send_step,fixture,initial,place/"timeout-out",purse,"",forbidden)
                assert len(purse.open)==1 and next(iter(purse.open.values()))["state"]=="返事待ち"
            finally:
                purse.guard.close()
        with patch.object(owner.wallet,"LAST",past):
            purse=wallet_at(place/"expired")
            try:
                fails(owner.wallet.Over,owner.send_step,fixture,initial,place/"expired-out",purse,"",forbidden)
                assert not purse.open
            finally:
                purse.guard.close()
    assert len(records)==12
    print("Dry run passed: 12 fake responses across the two routes; checked freeze, stop, return and materialization. Chargeable API calls: 0.")
