"""Exercise the live runner with an injected, local-only author transport."""
from datetime import datetime, timezone
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import owner
import adjudicate


def main():
    with (TemporaryDirectory() as folder,
          patch.object(owner.wallet,"LAST",datetime(2099,1,1,tzinfo=timezone.utc)),
          patch.object(owner,"MAX_ATTEMPTS",7)):
        base=Path(folder)
        out=base/"owner"
        ledger=base/"ledger"
        ledger.touch()
        fixture=owner.Fixture()
        sent={arm:[] for arm in owner.ARMS}
        old_env=os.environ.get(owner.pilot.KEY)
        os.environ[owner.pilot.KEY]="test-transport-no-network"
        try:
            for _ in range(14):
                before,next_call=owner.report(fixture,out,owner.engine.load_ledger(ledger))
                assert next_call and before["next"]
                _,arm,i,package=next_call
                old,_=owner.materialized(fixture,out,arm,i-1)
                def fake_wire(raw,key):
                    assert key=="test-transport-no-network"
                    body=json.loads(raw)
                    assert body["store"] is False and "tools" not in body
                    assert package[0]==raw
                    assert ("Stage 2, crash prefixes" in body["input"])==(i>=3)
                    assert ("Stage 3, maintenance" in body["input"])==(i>=5)
                    assert old in body["input"]
                    if i==1:
                        source=f"// {arm}-1\n"+old
                    else:
                        source=(f"<<<<<<< SEARCH\n// {arm}-{i-1}\n=======\n"
                                f"// {arm}-{i}\n>>>>>>> REPLACE\n")
                    return {"status":"completed","model":owner.checkpoint.MODEL,
                            "usage":{"input_tokens":5000,"output_tokens":9000},
                            "output":[{"type":"message","content":[{"type":"output_text",
                                      "text":json.dumps({"source":source})}]}]}
                owner.send(fixture,out,arm,ledger,fake_wire)
                after,waiting=owner.report(fixture,out,owner.engine.load_ledger(ledger))
                assert waiting is None and after["waiting_for_public_grade"]==[f"{i:02}-{arm}"]
                row=owner.load(out/owner.filename(arm,i,"reply"))
                assert row["candidate"].startswith(f"// {arm}-{i}\n")
                feedback={"partition":"public","fixture":fixture.sha,"arm":arm,"attempt":i,
                          "stage":owner.stage(i),"candidate_sha256":row["candidate_sha256"],
                          "test_groups":21,"total_groups":21}
                owner.check_feedback(row,feedback)
                owner.pilot.save(out/owner.filename(arm,i,"feedback"),feedback)
                sent[arm].append(i)
            assert sent=={arm:list(range(1,8)) for arm in owner.ARMS}
            rows=owner.engine.load_ledger(ledger)
            result,following=owner.report(fixture,out,rows)
            assert following is None and all(row["attempt"]==7 for row in result["matched_final_contract"].values())
            for arm in owner.ARMS:
                available,_=owner.budget(fixture,arm,8,fixture.inputs[owner.ARMS[arm]],None,0.07)
                assert available and available[1]<owner.MAX_OUTPUT and available[2]<=0.07
                nonexistent,reason=owner.budget(fixture,arm,8,fixture.inputs[owner.ARMS[arm]],None,0.001)
                assert nonexistent is None and reason=="money"
            packed=base/"return.tar.gz"
            owner.archive(fixture,out,rows,packed)
            restored=base/"restored"
            restored.mkdir()
            owner.extract(packed,fixture,restored)
            report,_=owner.report(fixture,restored,rows)
            assert report==result
            selected=base/"matched"
            adjudicate.select(packed,selected)
            pair=owner.load(selected/"pair.json")
            for arm,row in pair["selection"].items():
                assert row["attempt"]==7 and row["usd"]==0.35
                grade_dir=selected/f"{arm}-sealed"
                grade_dir.mkdir()
                owner.pilot.save(grade_dir/"result.json",{
                    "partition":"sealed","stage":3,"arm":arm,"candidate_sha256":row["candidate_sha256"],
                    "holdout_sha256":pair["holdout_sha256"],"verified_by_test":sorted(adjudicate.PROPERTY_NAMES)})
                claims={name:{"status":"verified","reason":"mock receipt","lines":[[1,1]]}
                        for name in adjudicate.PROPERTY_NAMES}
                if arm=="pank":
                    claims["aba"]["status"]="unknown"
                owner.pilot.save(selected/f"{arm}-review.json",{
                    "fixture":fixture.sha,"candidate_sha256":row["candidate_sha256"],"reviewer":"mock",
                    "elapsed_seconds":0.1,"groups":claims})
            adjudicate.score(selected)
            scored=owner.load(selected/"comparison.json")["arms"]
            assert (scored["c"]["score"],scored["pank"]["score"])==(21,20)
            with patch.object(owner.wallet,"LAST",datetime(2000,1,1,tzinfo=timezone.utc)):
                assert owner.report(fixture,out,rows)[0]["next"] is None
            assert len(rows)==14
            print("14 injected responses; both arms repaired across all stages, equal-cost selection, "
                  "budget adaptation, expiry and archive restoration verified. No API calls.")
        finally:
            if old_env is None:
                os.environ.pop(owner.pilot.KEY,None)
            else:
                os.environ[owner.pilot.KEY]=old_env


if __name__=="__main__":
    main()
