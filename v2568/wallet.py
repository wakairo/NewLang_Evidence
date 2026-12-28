"""通算の帳面。A、B、C、再試行、中断した呼出しの全部を、1つのファイルに足す。鍵は書かない。
  python3 wallet.py        今までの内わけを出す（何も送らない）

送る前に「最大額」を1行書き、返事が来たら実際の額で直す。返事が来る前に止まった呼出しは、最大額のまま残る。
だから、電源が落ちても、使った分を少なく数えることは無い。"""
import collections, contextlib, datetime, fcntl, json, os, pathlib, sys, threading, time

TOTAL = 18.0  # ドル。オーナーの決定（2026-12-27）。A、B、C の全部
CAPS = {"A": 3.0, "B": 5.0, "C": 10.0, "D": 2.0}  # D は 2026-12-28 に足した。使っていない C の枠の中で使う。通算は変えない
LAST = datetime.datetime(2027, 1, 1, tzinfo=datetime.timezone(datetime.timedelta(hours=9)))  # これより前（日本の時刻）
LONG = 272000  # 入力がこれを超える呼出しは、全部が高い単価になる
# 100万トークンのドル：入力、キャッシュ読み、キャッシュ書き（30分）、出力。長い入力の時の単価。2026-12-27 に公式の頁で確かめた
PRICES = {"gpt-6-luna": ((0.10, 0.01, 0.125, 0.50), (0.20, 0.02, 0.25, 0.75)),
          "gpt-6.1-terra": ((1.00, 0.05, 1.25, 5.00), (2.00, 0.10, 2.50, 7.50)),
          "gpt-6.2-sol": ((2.00, 0.10, 2.50, 10.00), (4.00, 0.20, 5.00, 15.00))}


class Over(Exception):
    """この呼出しを送ると、上限を超えうる"""


def cost(model, u):
    d, i = u.get("input_tokens_details") or {}, u.get("input_tokens", 0)
    r, w = d.get("cached_tokens", 0), d.get("cache_write_tokens", 0)
    p = PRICES[model][i > LONG]
    return ((i - r - w) * p[0] + r * p[1] + w * p[2] + u.get("output_tokens", 0) * p[3]) / 1e6


def worst(model, size, out):
    """送るバイト数と、出力の上限からの最大額。2.5バイトで1トークンと、多めに見る"""
    n = size / 2.5
    p = PRICES[model][n > LONG]
    return (n * max(p[0], p[2]) + out * p[3]) / 1e6


class Wallet:
    def __init__(s, stage, model, path=None, caps=CAPS, total=TOTAL):
        s.stage, s.model, s.cap, s.total, s.lock = stage, model, caps[stage], total, threading.Lock()
        s.path = pathlib.Path(path or pathlib.Path.home() / "pank-ledger.jsonl")
        s.path.touch(mode=0o600)
        s.guard = open(s.path)
        try:
            fcntl.flock(s.guard, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            sys.exit("帳面を、別の実行が使っています。前の実行が終わってから流してください。")
        s.open = read(s.path)
        s.n = max([int(k.rsplit("-", 1)[1]) for k in s.open] or [0])

    def used(s, stage=None):
        return sum(x["usd"] for x in s.open.values() if stage in (None, x["stage"]))

    def put(s, x):
        s.open[x["id"]] = x
        with open(s.path, "a") as f:
            f.write(json.dumps(x, ensure_ascii=False) + "\n"); f.flush(); os.fsync(f.fileno())

    def begin(s, run, most, attempt):
        with s.lock:
            if datetime.datetime.now(datetime.timezone.utc) >= LAST:
                raise Over("期限（12月31日）を過ぎたので送りません")
            if s.used(s.stage) + most > s.cap:
                raise Over(f"{s.stage} の上限 {s.cap:.0f}ドルに近づいたので止めました")
            if s.used() + most > s.total:
                raise Over(f"通算の上限 {s.total:.0f}ドルに近づいたので止めました")
            s.n += 1
            x = {"id": f"{s.stage}-{s.n}", "time": time.strftime("%F %T%z"), "stage": s.stage, "run": run, "model": s.model, "attempt": attempt, "state": "返事待ち", "usd": most}
            s.put(x)
            return x

    def end(s, x, state, usd, u=None):
        u = u or {}
        i, o = u.get("input_tokens_details") or {}, u.get("output_tokens_details") or {}
        with s.lock:
            s.put(x | {"state": state, "usd": usd, "input": u.get("input_tokens", 0), "cached": i.get("cached_tokens", 0), "cache_write": i.get("cache_write_tokens", 0),
                       "reasoning": o.get("reasoning_tokens", 0), "output": u.get("output_tokens", 0)})


def read(path):
    """同じ番号は、後の行が正しい。最後の行が途中で切れていても、その前の「返事待ち」が残る"""
    r = {}
    for line in pathlib.Path(path).read_text().splitlines():
        with contextlib.suppress(ValueError):
            x = json.loads(line)
            r[x["id"]] = x
    return r


def table(path):
    rows = collections.defaultdict(lambda: collections.Counter())
    for x in read(path).values():
        for k in (x["stage"], "通算"):
            r = rows[k]
            r["呼出し"] += 1; r["usd"] += x["usd"]; r["再試行"] += x["attempt"] > 1
            if x["state"] != "返事あり":
                r["返事なし"] += 1; r["返事なし額"] += x["usd"]
                continue
            p = PRICES[x["model"]][x["input"] > LONG]
            plain = x["input"] - x["cached"] - x["cache_write"]
            r["入力"] += x["input"]; r["推論"] += x["reasoning"]; r["出力"] += x["output"] - x["reasoning"]
            r["入力額"] += (plain * p[0] + x["cached"] * p[1] + x["cache_write"] * p[2]) / 1e6
            r["推論額"] += x["reasoning"] * p[3] / 1e6; r["出力額"] += (x["output"] - x["reasoning"]) * p[3] / 1e6
    out = []
    for k in [*sorted(set(rows) - {"通算"}), "通算"]:
        r, cap = rows[k], CAPS.get(k, TOTAL)
        out.append(f"{k}：${r['usd']:.4f}／{cap:.0f}ドル　呼出し {r['呼出し']}（うち再試行 {r['再試行']}、返事なし {r['返事なし']}）\n"
                   f"   入力 {r['入力']}（${r['入力額']:.4f}）　推論 {r['推論']}（${r['推論額']:.4f}）　答え {r['出力']}（${r['出力額']:.4f}）　返事なしの最大額 ${r['返事なし額']:.4f}")
    return "\n".join(out)


if __name__ == "__main__":
    p = pathlib.Path.home() / "pank-ledger.jsonl"
    print(table(p) if p.exists() else "まだ1度も送っていません。")
