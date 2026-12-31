# 区間台帳の修正・保証比較

## 準備

ダウンロードした `pank-v30-recovery-ledger-kit.tar.gz` をホームディレクトリに置きます。以前の試行で使った通算帳面 `$HOME/pank-ledger.jsonl` を使います。

```bash
mkdir -p "$HOME/pank-v30-recovery-kit"
tar -xzf "$HOME/pank-v30-recovery-ledger-kit.tar.gz" -C "$HOME/pank-v30-recovery-kit"
cd "$HOME/pank-v30-recovery-kit"
sha256sum -c SHA256SUMS
cd v2568/audit30/recovery-ledger
env -u PANK_PILOT_OPENAI_KEY python3 self_test.py
env -u PANK_PILOT_OPENAI_KEY python3 owner.py plan
```

上限はC、Pankそれぞれ1.125ドル、計2.25ドルです。通算18ドルを引き続き守ります。期限は2026年12月31日JST末です。初回の予約額、次に送る言語、残高を `plan` で確認します。鍵を設定する前の手順ではAPIを呼びません。

## 1件だけ送信

実行のたびに `python3 owner.py report` が表示する `next.command` を使います。空の履歴では最初はCです。以降は各課題段階の順番、公開判定の有無、両言語の費用に応じて決まります。

```bash
read -rsp 'APIキー: ' PANK_PILOT_OPENAI_KEY && export PANK_PILOT_OPENAI_KEY
printf '\n'
python3 owner.py step c
unset PANK_PILOT_OPENAI_KEY
python3 owner.py report
```

`next.command` が `step pank` のときは `python3 owner.py step pank` を使います。言語をフラグで自動実行するループはありません。課金を確認できなかった場合は予約を残し、追加送信を保留します。

## 公開判定を返す

チャットにアーカイブを添付すれば、こちらで公開判定を行えます。名前に今回の試行番号と言語を入れてください。

```bash
unset PANK_PILOT_OPENAI_KEY
python3 owner.py pack --archive "$HOME/pank-v30-recovery-ledger-01-c.tar.gz"
```

返却されたJSONをホームに置き、該当する判定だけを取り込みます。

```bash
python3 owner.py import-feedback c 1 --receipt "$HOME/01-c.feedback.json"
python3 owner.py report
```

WSLで公開判定まで行う場合は、GCC 14、Python 3、動作する `bwrap` が必要です。Pankには固定コミット `e165edcdaee105632f821ff88d74baec78dddc5b` のfrontendを使用します。前回の固定ビルドを再利用できます。固定ビルドを取り出す手順は下にあります。

```bash
unset PANK_PILOT_OPENAI_KEY
python3 owner.py grade c 1 --receipt "$HOME/01-c.feedback.json"
python3 owner.py import-feedback c 1 --receipt "$HOME/01-c.feedback.json"
python3 owner.py report
```

Pankの初回なら次のように実行します。2回目以降は `report` に出た回数に合わせてください。

```bash
python3 owner.py grade pank 1 --compiler "$HOME/pank-v30-checkpoint-compiler/build-frontend/newlangc" --receipt "$HOME/01-pank.feedback.json"
python3 owner.py import-feedback pank 1 --receipt "$HOME/01-pank.feedback.json"
python3 owner.py report
```

### 固定Pankを新しく用意する場合

```bash
PANK_RECOVERY_COMPILER_DIR="$HOME/pank-v30-checkpoint-compiler"
git clone --filter=blob:none https://github.com/wakairo/NewLang_Compiler.git "$PANK_RECOVERY_COMPILER_DIR"
git -C "$PANK_RECOVERY_COMPILER_DIR" checkout --detach e165edcdaee105632f821ff88d74baec78dddc5b
test "$(git -C "$PANK_RECOVERY_COMPILER_DIR" rev-parse HEAD)" = e165edcdaee105632f821ff88d74baec78dddc5b
CC=gcc-14 cmake -S "$PANK_RECOVERY_COMPILER_DIR" -B "$PANK_RECOVERY_COMPILER_DIR/build-frontend" -DCMAKE_BUILD_TYPE=Debug -DNEWLANG_FRONTEND_ONLY=ON
cmake --build "$PANK_RECOVERY_COMPILER_DIR/build-frontend" --target newlangc --parallel 2
```

## 最終返却

公開判定が揃い、`report` の `next` が空になったら最終アーカイブを返します。

```bash
unset PANK_PILOT_OPENAI_KEY
python3 owner.py report
python3 owner.py pack --archive "$HOME/pank-v30-recovery-ledger-final.tar.gz"
```

受け取り側で共通支出水準の候補を固定し、封印試験と独立レビューで、証明できた保証要件を数えます。公開試験に通った時点では請求可能な修正を打ち切りません。試行の配分と確定の規則は [PLAN.md](PLAN.md)、保証要件は [ASSURANCE.md](ASSURANCE.md) にあります。
