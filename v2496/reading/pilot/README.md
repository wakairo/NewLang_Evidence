# AIの読解の予備（Cだけ、54回）— オーナーのPCで走らせる

計画は `../PLAN.md` と、変更した所の `../PLAN2.md`、`../PLAN3.md`。**開始はオーナーが決める。まだ1回も走らせていない。**

## 用意（1回だけ）

1. claude.ai の Settings > Billing の「API credits」で、クレジットを受け取るConsoleの組織を選ぶ。**つないだ組織は、後から自分では変えられない。** 新しく加入した場合、受け取れるのは対象のプランになって7日後から。
2. その組織のConsoleで、この実験のための鍵を1つ作る。終わったら消してよい。
3. クレジットだけを使いたければ、Consoleで有料の残高を買わず、自動チャージも切っておく。クレジットが尽きるとAPIが止まり、プランには課金されない。

## 打つコマンド（WSLのUbuntu。`python3` と `git` だけ。`claude` は使わない）

```bash
mkdir pank-pilot && cd pank-pilot && git init -q
git remote add origin https://github.com/wakairo/NewLang_Evidence.git
git sparse-checkout set v2496/reading
git fetch -q --depth 1 --filter=blob:none origin COMMIT && git checkout -q FETCH_HEAD
cd v2496/reading/pilot
read -rsp '鍵: ' PANK_PILOT_KEY && export PANK_PILOT_KEY
```

最後の行は、鍵を貼ってEnter。画面にも履歴にも残らない。名前を `ANTHROPIC_API_KEY` にしないのは、Claude Codeがその名前を見つけると、プランの代わりに鍵を使うため。

| 順 | コマンド | 何が起きるか |
| --- | --- | --- |
| 1 | `python3 run.py check` | 何も送らない。題材のSHA-256と、費用の上限を確かめる |
| 2 | `python3 run.py probe` | 題材と無関係な足し算の例を1回だけ送る |
| 3 | `python3 run.py pilot` | 54回を1度に出して待つ。ふつう1時間以内、最長24時間。`Ctrl+C` で止めても、同じコマンドで続きから |
| 4 | `python3 run.py score` | 何も送らない。採点し、渡すファイルを1つ作る |

終わったら `unset PANK_PILOT_KEY`。

## 条件

- 送るのは `../PLAN3.md` に書いた項目だけ。道具、`fallbacks`、キャッシュ、構造化出力は使わない。
- 出す前に `count_tokens`（無料）で長さを数え、最も高くついた場合の費用が$15を超えるなら出さない。見込みは約$3、上限は約$9（`../cost3.txt`）。
- 鍵は環境変数から読むだけ。記録、画面、渡すファイルに出さない。鍵を持ったまま、別の宛先へは移らない。
- 答えたモデルが違えば止まる。拒否、途中で切れた答え、形の違う答えは結果に数える。
- サーバーの失敗と期限切れは「未実行」で、課金されない。同じコマンドで残りだけを出し直す。
- 答えなし（拒否、切れ、形違い）が54回の1割を超えたら、20%の判定をせずに、原因を先に調べる。
- 送った内容は、公式の説明では、Batchesの結果として29日、`claude-opus-5-6` の決まりとして30日、Anthropic側に残る。題材は公開済みで、秘密は無い。

## 確かめたこと

- `verify.txt`：18の誤りは全部、実際に起きる。重大度1の10件はASanが止め、重大度2の8件は漏れか結果の違いになる。正しい版は、同じ呼び手で全部通る。
- `test_run.txt`：外へ送らない偽のサーバーで、54回の全部、途中で止めた後の再開、返事を受け取れなかった時に2重に出さないこと、一部の失敗、拒否、切れ、別のモデル、鍵の誤り、残高不足、長すぎる入力を通した。鍵が残らないことも見た。
- **確かめていないこと：** 本物のAPIには、まだ1回も送っていない。偽のサーバーは公式の説明から作った。違いがあれば、題材を送る前に `probe` で見える（Batchesの部分だけは `pilot` で初めて通る）。

## 知っておくこと

- 18項目のうち1つ（T2-3）は、二重解放で今の試験が落ちる。渡す文にそのとおり書くので、見つけやすい。
- 変更後のコードだけを `gcc -Wall -Wextra` に通すと、2つ（T1-5、T2-4）は警告が出る。段階1は道具を渡さないので、読み手には伝えない。

| ファイル | 中身 |
| --- | --- |
| `sources.py`、`GUIDE_C.md`、`SYSTEM.txt`、`PROBE.txt` | 題材と、説明の文 |
| `prompts/`、`PROMPTS.sha256` | 渡す文の全文と、SHA-256の一覧 |
| `run.py` | 実行用プログラム |
| `verify.py`、`fake_server.py`、`test_run.sh` | 確かめる道具 |

## 2つ目のモデル（OpenAI、`gpt-6.2-sol`）— 走らせるかは、オーナーがまだ決めていない

計画は `../PLAN_OPENAI.md`。Claudeと同じ題材、同じ文、同じ採点で54回。見込み約$3、多くても約$9.4。**Claudeの予備より先に走らせてよい。** 結果を見ても、Claude側は何も変えない。

題材の取り方は上と同じ。鍵は、クレジットを付けた組織（platform.openai.com）で作る。

```bash
read -rsp '鍵: ' PANK_PILOT_OPENAI_KEY && export PANK_PILOT_OPENAI_KEY
python3 run_openai.py check
python3 run_openai.py probe
python3 run_openai.py pilot    # 数十分の見込み。止めても、同じコマンドで続きから
python3 run_openai.py score
unset PANK_PILOT_OPENAI_KEY
```

- `test_run_openai.txt`：外へ送らない偽のサーバーで、54回、残高切れの後の再開、拒否、切れ、別のモデル、鍵の誤りを通した。本物のAPIには、まだ1回も送っていない。
- 送った内容は、公式の説明では学習に使われず、不正利用の監視のために最長30日残る（`store: false`）。
- 誤り探しの題材なので、安全性の検査に掛かることがありうる。3回断られたら止まる。

## 安いモデル（OpenAI、`gpt-6-luna`）— 走らせるかは、オーナーがまだ決めていない

計画は `../PLAN_WEAK.md`。題材、文、採点は同じで54回。約$0.1、多くても約$0.5。鍵の入れ方と終わり方は上と同じで、コマンドだけが違う。

```bash
python3 run_luna.py check
python3 run_luna.py probe
python3 run_luna.py pilot
python3 run_luna.py score
```

渡すファイルは `~/pank-reading-pilot-luna-result.tar.gz`。`test_run_luna.txt` は、外へ送らない偽のサーバーで通した記録（見逃しの数は、偽の答えなので意味が無い）。

**`gpt-6.2-sol` の54回は終わった。** 結果は `../results/OPENAI_SOL.md`。
