from pathlib import Path
import hashlib
import json
import subprocess

fixture = Path("source/tests/fixtures")
original = {name: (fixture / f"live_tail_{name}.nl").read_text() for name in
            ["custody", "return", "packet_retained", "packet_fork"]}
sources = {name: (name, text) for name, text in original.items()}
s = original["return"]
start = s.index("return LiveTail {")
end = s.index("};", start) + 2
sources.update({
    "producer-tail": ("return", s[:start] + s[start + len("return "):end - 1] + s[end:]),
    "producer-local-return": ("return", s[:start] + s[start:end].replace(
        "return ", "let produced = ", 1) + "\n    return produced;" + s[end:]),
    "producer-local-tail": ("return", s[:start] + s[start:end].replace(
        "return ", "let produced = ", 1) + "\n    produced" + s[end:])
})
for name in ["custody", "packet_retained", "packet_fork"]:
    s = original[name]
    start = s.index("                    };", s.index("let packet = loan_read(")) + len("                    };")
    for hops in (1, 2):
        rebind = "\nlet moved=packet;\n"
        relay = "\nlet moved=relay(packet);\n"
        if hops == 2:
            rebind += "let final_packet=moved;\n"
            relay += "let final_packet=relay(moved);\n"
        import re
        suffix = re.sub(r"\bpacket\b", "moved" if hops == 1 else "final_packet", s[start:])
        sources[f"{name}-rebind-{hops}"] = (name, s[:start] + rebind + suffix)
        sources[f"{name}-relay-{hops}"] = (name,
            s[:start] + relay + suffix + "\nfn relay(x: LiveTail) -> LiveTail { let y=x; return y; }\n")
s = original["return"]
for site in ("head", "tail"):
    key = f"let OneBacking {{ allocation, raw }} = {site}_bundle;"
    assert key in s
    new = f"let carried = relay({site}_bundle);\nlet OneBacking {{ allocation, raw }} = carried;"
    sources[f"backing-relay-{site}"] = (
        "return", s.replace(key, new, 1) + "\nfn relay(x: OneBacking)->OneBacking { x }\n")
s = original["custody"]
sources["custody-refused"] = ("custody", s.replace(
    "let admit_flag = Option<ptr<Node>>::None;",
    "let admit_flag = Option<ptr<Node>>::Some(ptr_h);"))
for name in ("packet_retained", "packet_fork"):
    sources[f"{name}-some"] = (name, original[name].replace(
        "let policy=Option<ptr<Node>>::None;",
        "let policy=Option<ptr<Node>>::Some(ptr_h);"))
p = Path("evidence/baseline")
p.mkdir(exist_ok=True)
for name, (reference, text) in sources.items():
    source = p / (name + ".nl")
    data = text.encode()
    source.write_bytes(data)
    observed = {}
    for phase, flags in [("CHECK", ["--check"]), ("C17", [])]:
        command = ["./build/newlangc", *flags, str(source)]
        run = subprocess.run(command, capture_output=True)
        (p / (name + f".{phase}.out")).write_bytes(run.stdout)
        (p / (name + f".{phase}.err")).write_bytes(run.stderr)
        observed[phase] = {"argv": command, "status": run.returncode,
                           "stdout_bytes": len(run.stdout),
                           "first_diag": run.stderr.decode(errors="replace").splitlines()[:2]}
    print(json.dumps({"case":name, "fixture":reference, "bytes":len(data),
                      "SHA256":hashlib.sha256(data).hexdigest(), **observed}))
