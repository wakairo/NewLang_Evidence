# TerraのC対照をWSLで実行する

PankのTerra系列と同じWSL、固定カード、共通帳面を使う。指示は [#2568](https://github.com/wakairo/NewLang_Compiler/issues/2568) の第23回Terra C起動コメントにある固定Evidence SHAで行う。計画と費用、判定の線は [TERRA-C-PLAN.md](TERRA-C-PLAN.md)。C専用の結果先は `~/pank-d-terra-c`、帳面の段は `D-Terra-C`。

## 1. 固定版を取得（鍵なし）

下を上から一行ずつ実行する。固定SHAを聞かれたら、Issueの起動コメントに示した完全SHAを貼る。

```bash
read -rp 'Issueにある固定Evidence SHA: ' D_TC_REF
mkdir -p "$HOME/pank-2568-terra-c"
cd "$HOME/pank-2568-terra-c"
git init -q
git remote get-url origin 2>/dev/null || git remote add origin https://github.com/wakairo/NewLang_Evidence.git
test "$(git remote get-url origin)" = https://github.com/wakairo/NewLang_Evidence.git
git sparse-checkout set v2568
git fetch -q --depth 1 --filter=blob:none origin "$D_TC_REF"
git checkout -q --detach FETCH_HEAD
test "$(git rev-parse HEAD)" = "$D_TC_REF"
cd v2568/d
cat COMPILER
```

Compilerは `8df83439a403ee516c3917984af3ea309b626d8e`。版やremoteが違う、またはコマンドが失敗したら、その行で止める。

## 2. カードと箱を確認（鍵なし）

元の `~/cards-d.zip` を用意する。過去のカード展開先とDockerタグは使い回さず、TerraのC対照の名前で用意する。

```bash
umask 077
printf '%s  %s\n' 717b0cb1da8d00de3f3fbd9c5afc169910cc853fe127ad595ef04546b5013ae4 "$HOME/cards-d.zip" | sha256sum -c -
mkdir -p "$HOME/pank-cards-d-terra-c"
python3 -m zipfile -e "$HOME/cards-d.zip" "$HOME/pank-cards-d-terra-c"
(cd "$HOME/pank-cards-d-terra-c" && sha256sum -c --quiet SHA256SUMS)
docker info --format '{{.ServerVersion}}'
mkdir -p "$HOME/pank-2568-terra-c/compiler-src" compiler
git -C "$HOME/pank-2568-terra-c/compiler-src" init -q
git -C "$HOME/pank-2568-terra-c/compiler-src" fetch -q --depth 1 https://github.com/wakairo/NewLang_Compiler.git "$(cat COMPILER)"
test "$(git -C "$HOME/pank-2568-terra-c/compiler-src" rev-parse FETCH_HEAD)" = "$(cat COMPILER)"
git -C "$HOME/pank-2568-terra-c/compiler-src" archive FETCH_HEAD | tar -x -C compiler
cmp compiler/docs/reference/NewLang_v0_spec.md SPEC.md
D_TC_BASE=ubuntu:24.04
if docker image inspect pank-b >/dev/null 2>&1; then D_TC_BASE=pank-b; fi
docker build --build-arg BASE="$D_TC_BASE" -t pank-d-terra-c .
xargs -r -n 1 docker run --rm --network none -v "$HOME/pank-cards-d-terra-c:/bench/cards:ro" pank-d-terra-c python3 /bench/check_card.py < "$HOME/pank-cards-d-terra-c/draw.txt" > terra-c-card-check.log 2>&1 && printf '固定カードの自己試験に成功\n'
PANK_D_TEST_IMAGE=pank-d-terra-c python3 test_run.py
python3 test_terra_c.py
python3 run.py plan-terra-c --cards "$HOME/pank-cards-d-terra-c" --cards-archive "$HOME/cards-d.zip" --terra-cap 3
```

「固定カードの自己試験に成功」「全部よし」「課金API呼出しは0回」、`gpt-6.1-terra C`・固定カード4/4題・カードSHA-256確認がそろえば進む。カードの確認ログはローカルに置く。鍵なしの確認やDockerのビルドが失敗したら、止まった行と公開してよい診断だけをチャットで伝える。

## 3. オーナーが本番を実行

通算18ドルと2026-12-31 JSTの期限は既存のまま。C対照の上限は3ドルを提案。下の帳面で残額と以前の `D-Terra` 記録を確認してから上限を入力する。

```bash
cd "$HOME/pank-2568-terra-c/v2568/d"
ls -l "$HOME/pank-ledger.jsonl"
python3 ../wallet.py
read -rp 'Terra C上限（USD、提案3）: ' TERRA_C_CAP
unset CHANGE_TEST_SERVER
read -rsp '鍵: ' PANK_PILOT_OPENAI_KEY && export PANK_PILOT_OPENAI_KEY
printf '\n'
python3 run.py terra-c --cards "$HOME/pank-cards-d-terra-c" --cards-archive "$HOME/cards-d.zip" --terra-cap "$TERRA_C_CAP"
unset PANK_PILOT_OPENAI_KEY
```

- Ctrl+Cで中断できる。同じ作業場所・出力先・帳面・上限で手順3を再実行すると、完了済みの試行を飛ばす。途中の試行はその試行の最初から。
- 帳面、期限、上限の理由で止まったときは、停止理由と公開可能な集計を返す。結果の帳面を消したり、新しい帳面に振り替えたりしない。

## 4. 結果を返す（鍵なし）

```bash
cd "$HOME/pank-2568-terra-c/v2568/d"
python3 run.py report-terra-c --cards "$HOME/pank-cards-d-terra-c" --cards-archive "$HOME/cards-d.zip"
ls -l "$HOME/pank-d-terra-c.tar.gz"
```

Pankの結果を別の場所に置いてある場合は、集計行の末尾に `--terra-pank-out PANK_RESULT_DIRECTORY` を付ける。Issueには12ペアの**集計だけ**を貼る。`pank-d-terra-c.tar.gz` には試行の途中版と帳面が含まれるので、共有は同じプロジェクトのチャットに限る。鍵、カード、要求、生成コード、生ログをIssueやGitHubへ載せない。ペアがそろわない時は完了件数と停止理由を返し、勝敗の判定は保留する。
