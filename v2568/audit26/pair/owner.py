"""Owner-only paid steps for the public one-pair maintenance pilot."""
import argparse
import json
import os
from pathlib import Path
import sys
import tempfile
import urllib.error
import urllib.request

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import wallet  # Existing project ledger and deadline.

STAGE = "V26-One-Pair"
CAP = 0.50
MODEL = "gpt-6.1-terra"
OUT = 4096
KEY = "PANK_PILOT_OPENAI_KEY"
JOBS = [(job, arm) for job in ("maintain", "audit") for arm in ("c", "pank")]


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def request_body(job, arm, source, candidate=None):
    specification = (HERE / "CONTRACT.md").read_text()
    language = "C17" if arm == "c" else "Pank"
    if job == "maintain":
        instructions = f"Edit this {language} source for the one requested change. Return the whole source."
        field = "source"
    else:
        instructions = (
            f"Audit this {language} change independently. Judge ABI, result for all inputs, array bounds "
            "including input 4, integer widening and ownership/effects. For each state established, broken, "
            "or unknown, with a specific reason. Distinguish reading code from running a tool. State any "
            "external assumptions and remaining review."
        )
        field = "audit"
    prompt = f"{instructions}\n\n{specification}\nBaseline:\n{source}"
    if candidate is not None:
        prompt += f"\nCandidate for review:\n{candidate}"
    return {
        "model": MODEL, "reasoning": {"effort": "medium"}, "store": False,
        "max_output_tokens": OUT, "input": prompt,
        "text": {"format": {"type": "json_schema", "name": job, "strict": True,
                            "schema": {"type": "object", "properties": {field: {"type": "string"}},
                                       "required": [field], "additionalProperties": False}}},
    }


def encode(body):
    return json.dumps(body, ensure_ascii=False).encode()


def reservation(data):
    if len(data) > 32000:
        raise SystemExit("Request exceeds the preflight size limit.")
    # The public fixture is small. Allow one token per encoded byte plus framing.
    return (len(data) + 4096) * 1.25 / 1e6 + OUT * 5 / 1e6


def source_for(arm):
    return (HERE / ("fixed.c" if arm == "c" else "fixed.nl")).read_text()


def result_path(root, job, arm):
    return root / f"{job}-{arm}.json"


def latest_candidate(root, arm):
    prior = result_path(root, "maintain", arm)
    row = json.loads(prior.read_text()) if prior.is_file() else {}
    if row.get("state") != "completed":
        raise SystemExit("Complete the matching maintenance step first.")
    return row["result"]["source"]


def save(path, value):
    temporary = path.with_suffix(".tmp")
    with open(temporary, "w") as file:
        json.dump(value, file, ensure_ascii=False, indent=2)
        file.write("\n")
        file.flush()
        os.fsync(file.fileno())
    temporary.replace(path)


def production_transport(data, key):
    req = urllib.request.Request(
        "https://api.openai.com/v1/responses", data, method="POST",
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
    )
    with urllib.request.build_opener(NoRedirect).open(req, timeout=180) as stream:
        return json.loads(stream.read())


def run_step(job, arm, output, purse, key, transport):
    path = result_path(output, job, arm)
    if path.exists():
        saved = json.loads(path.read_text())
        print(f"{job} {arm}: {saved['state']} (existing result)")
        if saved["state"] != "completed":
            raise SystemExit("Return the stopped result without resubmitting.")
        return
    candidate = latest_candidate(output, arm) if job == "audit" else None
    data = encode(request_body(job, arm, source_for(arm), candidate))
    reserved = reservation(data)
    account = purse.begin(f"{job}-{arm}", reserved, 1)
    try:
        reply = transport(data, key)
    except urllib.error.HTTPError as exc:
        bill = reserved if exc.code >= 500 or exc.code == 408 else 0.0
        purse.end(account, f"失敗 {exc.code}", bill)
        raise SystemExit(f"HTTP {exc.code}; stop and retain the ledger.") from None
    except (OSError, ValueError):
        purse.end(account, "返事を受け取れない", reserved)
        raise SystemExit("No confirmed reply; stop and retain the reservation.") from None
    usage = reply.get("usage")
    if not isinstance(usage, dict) or "input_tokens" not in usage or "output_tokens" not in usage:
        raise SystemExit("Missing usage; stop and retain the reservation.")
    cost = wallet.cost(MODEL, usage)
    raw = [piece["text"] for row in reply.get("output", []) if row.get("type") == "message"
           for piece in row.get("content", []) if piece.get("type") == "output_text"]
    result = None
    try:
        payload = json.loads("".join(raw))
        field = "source" if job == "maintain" else "audit"
        if isinstance(payload, dict) and isinstance(payload.get(field), str) and payload[field].strip():
            result = {field: payload[field]}
    except (TypeError, ValueError):
        pass
    responded_model = str(reply.get("model", ""))
    model_ok = responded_model == MODEL or responded_model.startswith(MODEL+"-20")
    complete = result is not None and reply.get("status") == "completed" and model_ok
    state = "completed" if complete else "stopped"
    save(path, {"state": state, "job": job, "arm": arm, "model": responded_model,
                "usage": usage, "usd": cost, "result": result if complete else None})
    purse.end(account, "返事あり", cost, usage)
    print(f"{job} {arm}: {state}, USD {cost:.4f}")
    if not complete:
        raise SystemExit("Model result incomplete or unexpected; return the files without resubmitting.")


def plan(path):
    def examples(arm):
        source = source_for(arm)
        return (encode(request_body("maintain", arm, source)),
                encode(request_body("audit", arm, source, source)))
    estimate = sum(reservation(data) for arm in ("c", "pank") for data in examples(arm))
    print(f"{MODEL} medium, one maintenance and one independent audit per language")
    print(f"Four example reservations USD {estimate:.4f}; stage cap USD {CAP:.2f}, combined USD {wallet.TOTAL:g}")
    print(f"Deadline {wallet.LAST.isoformat()}; no requests sent")
    if path.is_file():
        print(wallet.table(path))


def self_test():
    calls = []
    def dry_transport(data, key):
        body = json.loads(data)
        job = body["text"]["format"]["name"]
        assert body["model"] == MODEL and body["store"] is False and not key
        calls.append(job)
        answer = {"source": "private-stand-in"} if job == "maintain" else {"audit": "fake judgement"}
        return {"status": "completed", "model": MODEL, "usage": {"input_tokens": 5, "output_tokens": 10},
                "output": [{"type": "message", "content": [{"type": "output_text", "text": json.dumps(answer)}]}]}
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        purse = wallet.Wallet(STAGE, MODEL, root / "ledger", caps={STAGE: CAP})
        try:
            for job, arm in JOBS:
                run_step(job, arm, root, purse, "", dry_transport)
            run_step("maintain", "c", root, purse, "", dry_transport)
            assert calls == ["maintain", "maintain", "audit", "audit"]
            assert len(wallet.read(root / "ledger")) == 4
        finally:
            purse.guard.close()
    print("Owner dry run passed; chargeable API calls: 0.")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("step", choices=["plan", "self-test", "maintain", "audit"])
    p.add_argument("arm", choices=["c", "pank"], nargs="?")
    p.add_argument("--ledger", type=Path, default=Path.home() / "pank-ledger.jsonl")
    p.add_argument("--out", type=Path, default=Path.home() / "pank-v26-private")
    a = p.parse_args()
    if a.step == "plan":
        return plan(a.ledger)
    if a.step == "self-test":
        return self_test()
    if not a.arm:
        p.error("state c or pank for an owner step")
    if not a.ledger.is_file():
        raise SystemExit("Use the existing shared ledger.")
    stages = {row["stage"] for row in wallet.read(a.ledger).values()}
    if not {"D-Terra", "D-Terra-C"} <= stages:
        raise SystemExit("Both previously recorded Terra stages are required in the shared ledger.")
    key = os.environ.get(KEY, "").strip()
    if not key:
        raise SystemExit("Owner key is missing.")
    os.umask(0o077)
    a.out.mkdir(mode=0o700, exist_ok=True)
    if a.out.stat().st_mode & 0o077:
        raise SystemExit("Use a private results directory (mode 700).")
    purse = wallet.Wallet(STAGE, MODEL, a.ledger, caps={STAGE: CAP})
    try:
        run_step(a.step, a.arm, a.out, purse, key, production_transport)
    except wallet.Over as exc:
        raise SystemExit(str(exc)) from None
    finally:
        purse.guard.close()


if __name__ == "__main__":
    main()
