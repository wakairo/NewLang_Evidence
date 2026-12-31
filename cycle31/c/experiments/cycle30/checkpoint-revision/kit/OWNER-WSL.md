# チェックポイント実装の修正付き比較

CとPankに同じ課題を出し、初回を含め各言語最大6回まで修正できます。公開試験の通過後は、境界・所有権・失敗時の保全・状態の公開・履歴の5項目を、候補と独立したレビュアーが確認します。共通の到達点には、同じソースで公開試験、5項目の根拠確認、最後の保留試験のすべてが必要です。

## 1. 固定版を取得して鍵なし確認

案内された40桁のEvidenceコミットを入力してください。途中の検証に失敗した場合は、その行で作業を止めます。

```bash
read -rp 'チェックポイント試験のEvidence固定SHA: ' CHECKPOINT_REF
mkdir -p "$HOME/pank-v30-checkpoint-revision-evidence"
cd "$HOME/pank-v30-checkpoint-revision-evidence"
git init -q
git remote get-url origin 2>/dev/null || git remote add origin https://github.com/wakairo/NewLang_Evidence.git
test "$(git remote get-url origin)" = https://github.com/wakairo/NewLang_Evidence.git
git sparse-checkout set v2568/audit26/pair v2568/audit27/difficulty v2568/audit29/owner-audit-4x v2568/audit30/change-authoring v2568/audit30/history-authoring v2568/audit30/checkpoint-revision
git fetch -q --depth 1 --filter=blob:none origin "$CHECKPOINT_REF"
git checkout -q --detach FETCH_HEAD
test "$(git rev-parse HEAD)" = "$CHECKPOINT_REF"
cd v2568/audit30/checkpoint-revision
sha256sum -c SHA256SUMS
test -s "$HOME/pank-ledger.jsonl"
env -u PANK_PILOT_OPENAI_KEY python3 owner.py plan
env -u PANK_PILOT_OPENAI_KEY python3 owner.py self-test
```

最初の2要求の予約額は `plan` に表示されます。修正の要求は実際の入力サイズごとに予約します。段階上限は$2.25、通算上限は$18、期限は2026年12月31日JST末です。同じgpt-6.1-terra mediumと同じ12,288出力上限で実行します。

## 2. まず初回の2件を送信

```bash
read -rsp 'APIキー: ' PANK_PILOT_OPENAI_KEY && export PANK_PILOT_OPENAI_KEY
printf '\n'
python3 owner.py step 1 c
python3 owner.py step 1 pank
unset PANK_PILOT_OPENAI_KEY
```

応答不明で止まった場合、予約を保持し、その時点の返却物を作成してください。確定した応答の状態と次の操作は鍵なしの `python3 owner.py report` で確認できます。

## 3. 初回の返却物を作る

公開試験と独立レビューに使うため、初回のアーカイブをこのチャットへ添付します。

```bash
python3 owner.py pack --archive "$HOME/pank-v30-checkpoint-revision-round1.tar.gz"
```

## 4. 公開確認と独立レビューの結果を取り込む

公開確認はチャット側で行えます。手元で同じ公開確認を行う場合、WSLに `bwrap`、GCC 14、Python 3、CMakeがあり、`bwrap` が使える場合は、固定Pankのために下記を実行します。ビルド済みの同じ固定版があれば、そのCLIを指定できます。

```bash
PANK_COMPILER_REF=e165edcdaee105632f821ff88d74baec78dddc5b
PANK_COMPILER_DIR="$HOME/pank-v30-checkpoint-compiler"
git clone --filter=blob:none https://github.com/wakairo/NewLang_Compiler.git "$PANK_COMPILER_DIR"
git -C "$PANK_COMPILER_DIR" checkout --detach "$PANK_COMPILER_REF"
test "$(git -C "$PANK_COMPILER_DIR" rev-parse HEAD)" = "$PANK_COMPILER_REF"
CC=gcc-14 cmake -S "$PANK_COMPILER_DIR" -B "$PANK_COMPILER_DIR/build-frontend" -DCMAKE_BUILD_TYPE=Debug -DNEWLANG_FRONTEND_ONLY=ON
cmake --build "$PANK_COMPILER_DIR/build-frontend" --target newlangc --parallel 2
PANK_CHECKPOINT_COMPILER="$PANK_COMPILER_DIR/build-frontend/newlangc"
```

公開確認は鍵を解除してから実行します。既定の隔離はネットワーク、台帳、元のホームへの接続を閉じます。返すのは先頭の診断または最大3つの公開対照です。

```bash
unset PANK_PILOT_OPENAI_KEY
python3 owner.py feedback 1 c
python3 owner.py feedback 1 pank --compiler "$PANK_CHECKPOINT_COMPILER"
python3 owner.py report
```

チャット側から公開確認の結果が返った場合は、該当する行を実行してください。

```bash
python3 owner.py import-feedback 1 c --receipt "$HOME/1-maintain-c.feedback.json"
python3 owner.py import-feedback 1 pank --receipt "$HOME/1-maintain-pank.feedback.json"
python3 owner.py report
```

公開確認を通過した候補には、続いて独立レビューの結果が返ります。受け取ったファイルに対応する行だけを実行してください。

```bash
python3 owner.py import-review 1 c --receipt "$HOME/1-maintain-c.review.json"
python3 owner.py import-review 1 pank --receipt "$HOME/1-maintain-pank.review.json"
python3 owner.py report
```

別の回ならコマンドの回番号とファイル名を合わせます。公開確認とレビューはいずれも候補と資料の指紋で照合します。未確認の項目や反例があれば、当該言語に次の修正機会が残ります。

## 5. 必要な行だけ追加実行

`report` の `next` に従います。両言語とも第2回の修正が必要なら、順番はPank、Cです。公開試験と独立レビューの両方を通った候補はそこで固定します。

```bash
read -rsp 'APIキー: ' PANK_PILOT_OPENAI_KEY && export PANK_PILOT_OPENAI_KEY
printf '\n'
python3 owner.py step 2 pank
python3 owner.py step 2 c
unset PANK_PILOT_OPENAI_KEY
python3 owner.py pack --archive "$HOME/pank-v30-checkpoint-revision-round2.tar.gz"
```

次の回も `next` の行を実行します。上限は第6回です。確定済みの応答への再操作は、保存済み結果を表示します。

## 6. 最終返却

```bash
unset PANK_PILOT_OPENAI_KEY
python3 owner.py report
python3 owner.py pack
ls -l "$HOME/pank-v30-checkpoint-revision.tar.gz"
```

返却ファイルは `pank-v30-checkpoint-revision.tar.gz` です。試行が終わると、チャット側で各言語の最後に適用できた候補を保留試験で一度だけ測ります。 [比較条件](PLAN.md) · [共通の保証要件](ASSURANCE.md)
