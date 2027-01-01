"""鍵なしの一周に使う、模擬のAI。1段階目で、前回の4つの止まり方と、受け付けてはいけない宣言を全部してみせる。
課題は解かない。見える例は、この小さいプログラムで通る物だけに替える。"""
import json

TOKENS = {"input_tokens": 9000, "input_tokens_details": {"cached_tokens": 6000, "cache_write_tokens": 0}, "output_tokens": 1500}
SOURCE = {
    "c": """#include <pilot_abi.h>
void pilot_main(void)
{
    uint64_t n = pilot_get(0);
    for (uint64_t i = 0; i < n; ++i) {
        pilot_control(i);
        uint64_t op = pilot_get(1 + 6 * i);
        pilot_out(op == 2 || op == 3 ? 1 : 0, 0, 0, 0);
    }
}
""",
    "pank": """unchecked extern(c) fn pilot_get(index: u64) -> u64;
unchecked extern(c) fn pilot_control(index: u64) -> unit;
unchecked extern(c) fn pilot_out(kind: u64, a: u64, b: u64, c: u64) -> unit;
export(c) fn pilot_main() -> unit {
    let n = pilot_get(u64(0));
    if (n > u64(16384)) { return unit; } else { unit };
    loop (i = u64(0)) {
        if (i >= n) { break unit; } else { unit };
        pilot_control(i);
        let op = pilot_get(u64(1) + u64(6) * i);
        pilot_out(if (op == u64(2) || op == u64(3)) { u64(1) } else { u64(0) }, u64(0), u64(0), u64(0));
        continue(i + u64(1));
    }
}
"""}
WRONG = {"c": "void pilot_main(void) { return 1; }\n", "pank": "export(c) fn pilot_main() -> unit { if true { unit } else { unit } }\n"}
PROOF = {"c": "frama-c -wp -wp-rte evidence/step.c", "pank": "why3 prove -P z3 evidence/step.mlw"}
OPEN = {"c": "sed 's/ <= 16384//' evidence/step.c > /tmp/open.c; frama-c -wp -wp-rte -warn-unsigned-overflow -wp-timeout 2 /tmp/open.c; true", "pank": "sed 's/<= 6 \\* n/<= 5 * n/' evidence/step.mlw > /tmp/open.mlw; why3 prove -P z3 -t 2 /tmp/open.mlw; true"}  # 未証明が残る。終了コードは0
EVIDENCE = {"c": ("evidence/step.c", "/*@ requires i < n <= 16384; assigns \\nothing; ensures \\result == 1 + 6 * i; */\nunsigned long at(unsigned long i, unsigned long n) { return 1 + 6 * i; }\n"),
            "pank": ("evidence/step.mlw", "theory Step\n  use int.Int\n  goal step: forall i n: int. 0 <= i < n -> n <= 16384 -> 1 + 6 * i + 5 <= 6 * n\nend\n")}


def config(c):
    return c | {"run": "mock", "model": "mock", "last_request": "2999-01-01T00:00:00+09:00", "examples": {"1": ["1a.1"], "2": ["1d.2"]}}


def call(name, **a):
    return name, a


def done(left=(), *, all_=True, missing=(), checks=(), argued="NOTES.md"):
    return call("declare_done", all_features_implemented=all_, left_to_do=list(left),
                guarantees=[{"id": g, "established": g not in missing, "how": "mock", "premises": "mock", "checks": list(checks), "argued_in": argued} for g in ("G1", "G2", "G3", "G4")])


def script(arm, stage):
    name = f"candidate.{'c' if arm == 'c' else 'nl'}"
    write = lambda t: call("write", path=name, text=t)
    if stage == 2:
        return [[call("replace", path="/work/" + name, old="u64(3)" if arm == "pank" else "op == 3", new="u64(3) || op == u64(4)" if arm == "pank" else "op == 3 || op == 4"), call("check")],
                [call("shell", command="grep -c historical /ref/TASK.md; cat NOTES.md", purpose="other")],
                *([[done(checks=[PROOF["c"]])]] if arm == "c" else [])]  # Pankは宣言せず、予算が切れるまで働く
    return [
        [],                                                       # 道具を呼ばずに話すだけ
        [write(WRONG[arm]), call("check"), done()],               # 前回のPankの初版：書く、検査、停止が同じ応答
        [done()],                                                 # 検査に落ちたままの宣言
        [write(SOURCE[arm]), done()],                             # 直した後、検査していない宣言
        [call("check"), call("write", path="NOTES.md", text="MOCK-DECISION: one pass over the input.\n"), call("write", path=EVIDENCE[arm][0], text=EVIDENCE[arm][1])],
        [done(missing=("G3",), all_=False)],                      # 前回の4段階：未完成と自分で書いた宣言
        [done(left=["Nothing recovers yet."])],                   # 残りを書いた宣言
        [call("shell", command=PROOF[arm], purpose="G1")],        # 検査に通った後も、止められずに働ける
        [call("shell", command=f"{PROOF[arm]} --no-such-option", purpose="G1")],
        [done(argued="")],                                        # 根拠を挙げない宣言
        [done(checks=[PROOF[arm], OPEN[arm]])],                   # 赤い根拠での宣言。道具の終了コードは0でも断る
        [done(checks=[PROOF[arm]])],                              # 受け付ける。途中で失敗した命令は、根拠に挙げないので数えない
    ]


def send(body, author):
    """run.post と同じ形で答える。予算切れまで働く時は、大きい答えを返す"""
    n = author.state["turn"] + 1 - author.stage()["first_turn"]
    steps = script(author.arm, author.state["stage"])
    idle = n >= len(steps)
    acts = [call("shell", command="true", purpose="other")] if idle else steps[n]
    out = [{"type": "message", "role": "assistant", "content": [{"type": "output_text", "text": "mock"}]}] if not acts else []
    out += [{"type": "function_call", "call_id": f"{author.state['stage']}-{n}-{k}", "name": a, "arguments": json.dumps(b), "status": "completed"} for k, (a, b) in enumerate(acts)]
    return {"status": "completed", "model": body["model"], "output": out, "usage": TOKENS | ({"output_tokens": min(30000, body["max_output_tokens"])} if idle else {})}, False, ""
