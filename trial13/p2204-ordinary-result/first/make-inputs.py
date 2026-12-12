import hashlib
import json
from pathlib import Path


here = Path(__file__).resolve().parent
inputs = here / "inputs"
inputs.mkdir()


def program(success_type, condition, success_value=37, error_value=91,
            reverse=False):
    result = f"Result<{success_type}, u8>"
    adapter_arms = [
        "        Ok(actual) => { actual },",
        f"        Err(failure) => {{ return {result}::Err(failure); }},",
    ]
    caller_arms = [
        "        Ok(value) => { let accepted = value; unit },",
        "        Err(error) => { let reported = error; unit },",
    ]
    if reverse:
        adapter_arms.reverse()
        caller_arms.reverse()
    adapter_match = "\n".join(adapter_arms)
    caller_match = "\n".join(caller_arms)
    return f"""fn select_value(ready: bool, good: {success_type}, bad: u8) -> {result} {{
    if (ready) {{
        {result}::Ok(good)
    }} else {{
        {result}::Err(bad)
    }}
}}

fn acknowledge(payload: {success_type}) -> {success_type} {{
    payload
}}

fn deliver(ready: bool, first: {success_type}, second: u8) -> {result} {{
    let incoming = select_value(ready, first, second);
    let success = match incoming {{
{adapter_match}
    }};
    let completed = acknowledge(success);
    {result}::Ok(completed)
}}

fn main() -> unit {{
    let ready = usize({1 if condition else 4}) < usize(2);
    let first = {success_type}({success_value});
    let second = u8({error_value});
    let received = deliver(ready, first, second);
    match received {{
{caller_match}
    }};
    unit
}}
"""


cases = {}
for success_type, value in [("u8", 37), ("usize", 301)]:
    for ok in (True, False):
        name = f"{success_type}-{'ok' if ok else 'err'}"
        cases[name] = (
            program(success_type, ok, value, reverse=success_type == "usize"),
            {"tag": "Ok" if ok else "Err", "payload": value if ok else 91,
             "acknowledge_calls": int(ok)})

text = cases["u8-ok"][0]
wide = cases["usize-ok"][0]
err = "        Err(failure) => { return Result<u8, u8>::Err(failure); },\n"
assert text.count(err) == 1
cases.update({
    "same-u8-ok": (program("u8", True, 53, 53), {"tag": "Ok", "payload": 53,
                                               "acknowledge_calls": 1}),
    "same-u8-err": (program("u8", False, 53, 53), {"tag": "Err", "payload": 53,
                                                 "acknowledge_calls": 0}),
    "missing-arm": (text.replace(err, ""), {"check": "reject nonexhaustive"}),
    "duplicate-arm": (text.replace(err, err + err), {"check": "reject duplicate"}),
    "wrong-payload": (wide.replace("::Ok(good)", "::Ok(bad)", 1),
                      {"check": "reject wrong payload type"}),
    "wrong-return": (text.replace("return Result<u8, u8>::Err(failure);",
                                  "return failure;", 1),
                     {"check": "reject wrong Return type"}),
    "wrong-instantiation": (
        text.replace("return Result<u8, u8>::Err(failure);",
                     "return Result<usize, u8>::Err(failure);", 1),
        {"check": "reject wrong Result type even with identical Err payload type"}),
    "constructor-only": (
        "fn main() -> unit { let value = Result<u8, u8>::Ok(u8(37)); unit }\n",
        {"check": "scalar Result construction"}),
    "signature-only": (
        "fn forward(value: Result<u8, u8>) -> Result<u8, u8> { value }\n"
        "fn main() -> unit { unit }\n",
        {"check": "scalar Result signature"}),
    "scalar-control": (
        "fn echo(payload: u8) -> u8 { payload }\n"
        "fn main() -> unit { let value = echo(u8(37)); unit }\n",
        {"check": 0, "c17": 0}),
})
oracle = {}
for name, (text, expected) in cases.items():
    raw = text.encode()
    (inputs / f"{name}.nl").write_bytes(raw)
    oracle[name] = {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest(),
                    "expected": expected}
(here / "oracle.json").write_text(json.dumps(oracle, indent=2) + "\n")
