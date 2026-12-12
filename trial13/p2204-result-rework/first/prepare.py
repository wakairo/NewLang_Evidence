import hashlib
import json
from pathlib import Path

root = Path(__file__).resolve().parent
fixture = Path("/workspace/scratch/p2204-implementation/source/tests/p2204")
wide = (fixture / "usize-err.nl").read_text()
wide = wide.replace("select_value", "parse_batch").replace("deliver", "finish_batch")
wide = wide.replace("acknowledge", "take_success").replace("301", "613").replace("91", "47")
wide = wide.replace("    let incoming = parse_batch(ready, first, second);\n", "")
wide = wide.replace("match incoming {", "match parse_batch(ready, first, second) {")
wide = wide.replace("Err(failure) => { return Result<usize, u8>::Err(failure); },",
                    "Err(failure) => { let saved = failure; return Result<usize, u8>::Err(saved); },")
ok = wide.replace("usize(4) <", "usize(1) <")
result = wide.replace("fn take_success(payload: usize) -> usize {",
                      "fn take_success(payload: Result<usize, u8>) -> Result<usize, u8> {")
result = result.replace("Ok(actual) => { actual },",
                        "Ok(actual) => { Result<usize, u8>::Ok(actual) },")
result = result.replace("    let completed = take_success(success);\n    Result<usize, u8>::Ok(completed)",
                        "    take_success(success)")
known = ok.replace(
    "    if (ready) {\n        Result<usize, u8>::Ok(good)\n    } else {\n        Result<usize, u8>::Err(bad)\n    }",
    "    Result<usize, u8>::Ok(good)")
assert known != ok
known_err = known.replace("    Result<usize, u8>::Ok(good)", "    Result<usize, u8>::Err(bad)")
samples = {
    "direct-scalar-ok": (ok, 1, 613),
    "direct-scalar-err": (wide, 2, 47),
    "direct-local-ok": (ok.replace("{ actual },", "{ let scratch = actual; scratch },"), 1, 613),
    "direct-local-err": (wide.replace("{ actual },", "{ let scratch = actual; scratch },"), 2, 47),
    "direct-call-in-ok": (ok.replace("{ actual },", "{ take_success(actual) },"), 1, 613),
    "direct-result-err": (result, 2, 47),
    "direct-result-ok": (result.replace("usize(4) <", "usize(1) <"), 1, 613),
    "known-ok": (known, 1, 613),
    "known-err": (known_err, 2, 47),
    "known-unit": (known.replace("let success = match", "match").replace("{ actual },", "{ let observed = actual; unit },").replace("take_success(success)", "take_success(first)"), 1, 613),
}
manifest = {}
for name, (text, tag, value) in samples.items():
    source = root / "inputs" / (name + ".nl")
    source.write_text(text)
    data = source.read_bytes()
    manifest[name] = dict(bytes=len(data), sha256=hashlib.sha256(data).hexdigest(),
                          expected_tag=tag, expected_payload=value)
(root / "oracle.json").write_text(json.dumps(manifest, indent=2) + "\n")
