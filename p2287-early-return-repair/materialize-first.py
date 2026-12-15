from pathlib import Path
import hashlib
import json

root = Path(__file__).parent / "first"
new = """fn checked_count(n: usize) -> u16 {
    if (n > usize(65534)) {
        return u16(187);
    } else {
        unit
    };
    u16(n + usize(1))
}

"""
main = """fn main() -> unit {
    let observed = checked_count(usize(N));
    observed;
    unit
}
"""
reversed_arm = new.replace(
    "if (n > usize(65534)) {\n        return u16(187);\n    } else {\n        unit",
    "if (usize(65534) >= n) {\n        unit\n    } else {\n        return u16(187);",
)
bound = new.replace("    u16(n + usize(1))", "    let count = n + usize(1);\n    u16(count)")
same_if = """fn checked_count(n: usize) -> u16 {
    if (n > usize(65534)) {
        return u16(187);
    } else {
        u16(n + usize(1))
    }
}

"""
branching = new.replace("return u16(187);", "u16(187)").replace("        unit\n", "        u16(0)\n")
typed = """fn checked_count(n: u32) -> u16 {
    if (n > u32(65534)) {
        return u16(201);
    } else {
        unit
    };
    u16(n + u32(1))
}

"""
with_cases = {
    "early-return": (new + main.replace("N", "65535"), 187),
    "definition-only": (new + "fn main() -> unit { unit }\n", None),
    "reaches-boundary": (new + main.replace("N", "65534"), 65535),
    "reversed-return": (reversed_arm + main.replace("N", "65536"), 187),
    "branch-local-conversion": (same_if + main.replace("N", "65536"), 187),
    "bound-result": (bound + main.replace("N", "65535"), 187),
    "arrival-out-of-range": (new.replace("65534", "65535") + main.replace("N", "65535"), "NUMERIC-CONVERSION-PRECISION"),
    "normal-join-out-of-range": (branching + main.replace("N", "65535"), "INTEGER-ARITHMETIC-PRECISION"),
    "known-out-of-range": ("fn main() -> unit { let n = usize(65535); let bad = u16(n + usize(1)); bad; unit }\n", "NUMERIC-CONVERSION-RANGE"),
    "uint32-early-return": (typed + main.replace("usize(N)", "u32(65535)"), 201),
}
oracle = {}
for name, (source, predicted) in with_cases.items():
    path = root / (name + ".pank")
    data = source.encode()
    path.write_bytes(data)
    oracle[name] = {"source_bytes": len(data), "source_sha256": hashlib.sha256(data).hexdigest(), "predicted": predicted}
(root / "oracle.json").write_text(json.dumps(oracle, indent=2) + "\n")
