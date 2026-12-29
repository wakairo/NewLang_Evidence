"""Display the review scope for the fixed lookup example and its two changes."""
import argparse
import hashlib
import json
import pathlib


def digest(data):
    return hashlib.sha256(data).hexdigest()


def effect_row(path):
    for line in path.read_text().splitlines():
        row = json.loads(line)
        if row.get("function") == "record_index":
            return row
    return {}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("measurements", type=pathlib.Path)
    parser.add_argument("--omit-effect", action="store_true")
    args = parser.parse_args()
    source = pathlib.Path(__file__).with_name("lookup.nl").read_bytes()
    root = args.measurements
    changed = (root / "disjoint.nl").read_bytes()
    altered = (root / "changed-bound.nl").read_bytes()
    if (changed != source.replace(b"store(state, index);", b"store(state, usize(0));")
            or altered != source.replace(b"len(samples) - usize(1)", b"len(samples)")):
        parser.error("measurements are from another example")
    before = effect_row(root / "baseline/audit.jsonl")
    after = {} if args.omit_effect else effect_row(root / "disjoint/audit.jsonl")
    expected = [{"kind": "Change", "parameter": "state", "place": "."}]
    reaffirmed = all(row.get("effects_known") and row.get("effects") == expected for row in (before, after))
    print(json.dumps([
        {
            "source_sha256": digest(changed),
            "change": "record_index の本体",
            "expired": ["record_index の変更前の本体を根拠にした書込み範囲"],
            "rechecked": ["別の局所 state への書込みだけ"] if reaffirmed else [],
            "human_review": ["外部呼出しのサンプル領域の寿命・初期化契約"]
            + ([] if reaffirmed else ["record_index の書込み範囲と lookup の添字保証"]),
            "index_check": "同じ効果の記録あり" if reaffirmed else "不明",
        },
        {
            "source_sha256": digest(altered),
            "change": "last_index の返す上限",
            "expired": ["lookup の上限と長さの関係"],
            "rechecked": [line for line in (root / "changed-bound.check").read_text().splitlines()
                          if "[SPAN-ELEMENT-BOUNDS]" in line],
            "human_review": ["last_index の出力契約と lookup の分岐・添字"],
            "index_check": "CHECKとC生成の両方で拒否",
        },
    ], ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
