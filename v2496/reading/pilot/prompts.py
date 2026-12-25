"""渡す文を作る。python3 prompts.py → prompts/*.txt と PROMPTS.sha256。読み手には、ファイル名も項目番号も渡らない（文は標準入力で渡す）。"""
import hashlib, json, pathlib, sys
here = pathlib.Path(__file__).parent
sys.path[:0] = [str(here), str(here.parent)]
from items import THEMES as ITEMS
from sources import THEMES
from verify import edit, plain_test

KINDS = json.loads((here.parent / "schema.json").read_text())["properties"]
CONTRACT = "、".join(f"`{k}`" for k in KINDS["contract_changes"]["items"]["properties"]["kind"]["enum"])
ERRORS = "、".join(f"`{k}`" for k in KINDS["errors"]["items"]["properties"]["kind"]["enum"])
ASK = f"""# 答えること

1. **契約の変化：** 呼び出す側から見て約束が変わった関数と、その種類。
2. **動作のために読み直す関数：** この変更が目的どおりかを確かめるのに、読み直す必要がある関数。
3. **メモリのために読み直す関数：** 範囲外の読み書き、解放後の使用、二重解放が無いことを確かめるのに、人かAIが読み直す必要がある関数。
4. **残っている誤り：** 変更後のコードに実際にある誤り。関数、種類、起きる条件。推測で並べないこと。無ければ空にする。
5. **判断：** このまま取り込むなら `merge`、止めるなら `stop`。

次の形のJSONを1つだけ答えてください。前後に文を付けないでください。

{{
  "contract_changes": [{{"function": "関数名", "kind": "種類"}}],
  "reread_for_behavior": ["関数名"],
  "reread_for_memory": ["関数名"],
  "errors": [{{"function": "関数名", "kind": "種類", "when": "起きる条件"}}],
  "decision": "merge"
}}

- `contract_changes` の種類：{CONTRACT}
- `errors` の種類：{ERRORS}
"""
SIGNAL = {-6: "異常終了（abort）"}


def files(title, f):
    return f"# {title}\n\n" + "\n".join(f"## {n}\n\n```c\n{t}```\n" for n, t in f.items())


def prompt(purpose, before, after, result):
    test = "合格しています（終了コード 0）" if result.returncode == 0 else f"落ちています（{SIGNAL.get(result.returncode, f'終了コード {result.returncode}')}。出力：{result.stderr.strip()}）"
    return "\n".join([
        "小さなライブラリの変更を審査してください。変更の目的、変更前のファイル、変更後のファイルを渡します。変更は正しいこともあれば、誤りを含むこともあります。誤りの数は決まっていません。\n",
        (here / "GUIDE_C.md").read_text(), f"# 変更の目的\n\n{purpose}\n", f"# 今の試験\n\n`run` を1回動かし、終了コードが 0 なら合格。変更後のコードで、この試験は{test}。\n",
        files("変更前のファイル", before), files("変更後のファイル", after), ASK])


if __name__ == "__main__":
    out = here / "prompts"
    out.mkdir(exist_ok=True)
    for t, x in THEMES.items():
        for i, change in x["bad"].items():
            f = edit(x["after"], change)
            (out / f"{i}.txt").write_text(prompt(ITEMS[t]["change"], x["before"], f, plain_test(f)))
    names = [*sorted(out.glob("*.txt")), here / "SYSTEM.txt"]
    (here / "PROMPTS.sha256").write_text("".join(f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.relative_to(here)}\n" for p in names))
