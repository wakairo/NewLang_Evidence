"""Dry run the audit schedule, schema, spend guards and allowlisted return."""
import datetime
import json
from pathlib import Path
import tarfile
import tempfile
from unittest.mock import patch

import owner


def forbidden(*unused):
    raise AssertionError("An unexpected transport was used.")


def fails(kind, fn, *args):
    try:
        fn(*args)
    except kind:
        return
    raise AssertionError(f"Expected {kind.__name__}.")


def wallet_at(path, cap=owner.CAP):
    engine=owner.engine
    return engine.wallet.Wallet(owner.STAGE,engine.MODEL,path,caps={owner.STAGE:cap})


def main():
    engine=owner.engine
    future=datetime.datetime(2099,1,1,tzinfo=datetime.timezone.utc)
    past=datetime.datetime(2000,1,1,tzinfo=datetime.timezone.utc)
    with tempfile.TemporaryDirectory() as tmp, patch.object(engine.pilot,"production_transport",forbidden):
        base=Path(tmp)
        with patch.object(engine.wallet,"LAST",future):
            fixture=owner.Fixture(owner.HERE)
            assert len(owner.STEPS)==16 and len(fixture.sources)==8 and len({s.label for s in owner.STEPS})==16
            purse=wallet_at(base/"ledger")
            out=base/"out"
            try:
                fails(ValueError,engine.run_step,fixture,owner.STEPS[1],out,purse,"",forbidden)
                for s in owner.STEPS:
                    def transport(raw,key):
                        body=json.loads(raw)
                        assert not key and not body["store"] and "tools" not in body
                        assert "previous_response_id" not in body
                        text=body["input"]
                        assert fixture.sources[s.level,s.arm] in text
                        assert ("Scoped verification evidence for candidate SHA-256" in text)==(s.role=="evidence")
                        assert "KEY.md" not in text and "observations.json" not in text
                        audit={field: ("unassessed" if field in owner.CHECKS else "Mock audit field only") for field in engine.AUDIT_FIELDS}
                        assert all(body["text"]["format"]["schema"]["properties"][field]["enum"]==list(owner.DECISIONS) for field in owner.CHECKS)
                        return {"model":engine.MODEL,"status":"completed",
                                "usage":{"input_tokens":100,"output_tokens":50},
                                "output":[{"type":"message","content":[{"type":"output_text","text":json.dumps(audit)}]}]}
                    engine.run_step(fixture,s,out,purse,"",transport)
                engine.run_step(fixture,owner.STEPS[0],out,purse,"",forbidden)
                summary=engine.report_data(fixture,out,purse.open)
                assert summary["completed"]==summary["planned"]==16 and len(purse.open)==16
                assert "Mock audit field" not in json.dumps(summary)
                (out/"stray.txt").write_text("Unrelated private input")
                returned=base/"private.tar.gz"
                engine.pack(fixture,out,purse.open,returned)
                with tarfile.open(returned) as archive:
                    assert len(archive.getmembers())==18 and "stray.txt" not in archive.getnames()
                fails(FileExistsError,engine.pack,fixture,out,purse.open,returned)
            finally:
                purse.guard.close()

            purse=wallet_at(base/"superseded-ledger")
            try:
                old=purse.begin(owner.STEPS[0].label, 0.02, 1)
                purse.end(old, "返事あり", 0.01)
                fails(ValueError,engine.run_step,fixture,owner.STEPS[0],base/"revised",purse,"",forbidden)
                assert len(purse.open)==1
            finally:
                purse.guard.close()

            purse=wallet_at(base/"interruption-ledger")
            out=base/"interrupted"
            def unknown(*unused):
                raise TimeoutError()
            try:
                fails(ValueError,engine.run_step,fixture,owner.STEPS[0],out,purse,"",unknown)
                fails(ValueError,engine.run_step,fixture,owner.STEPS[0],out,purse,"",forbidden)
                assert len(purse.open)==1 and next(iter(purse.open.values()))["state"]=="返事待ち"
            finally:
                purse.guard.close()
            purse=wallet_at(base/"limit-ledger",0.00001)
            try:
                fails(engine.wallet.Over,engine.run_step,fixture,owner.STEPS[0],base/"cap",purse,"",forbidden)
                assert not purse.open
            finally:
                purse.guard.close()
        with patch.object(engine.wallet,"LAST",past):
            purse=wallet_at(base/"expired-ledger")
            try:
                fails(engine.wallet.Over,engine.run_step,fixture,owner.STEPS[0],base/"expired",purse,"",forbidden)
                assert not purse.open
            finally:
                purse.guard.close()
    print("Dry run passed: sixteen independent fake audits, bounded cost, stop and private archive. Chargeable API calls: 0.")
