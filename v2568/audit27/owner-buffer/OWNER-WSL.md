# 第27回の所有者バッファ比較を流す手順

CとPankで1回ずつ同じ変更を行い、別の会話で1回ずつ同じ形式の監査を行う。モデルは `gpt-6.1-terra` medium、最大6,144出力トークンずつ。見込み0.04〜0.12ドル、架空応答の予約見本は4件計0.1683ドル、今回の段の上限は0.60ドル。既存通算18ドル、実行期限は2026年12月31日JST。既存の通算帳面が正本。各手順を一行ずつ実行し、エラーの行で止める。

## 1. 固定版を取得する（鍵なし）

チャットまたは #2568 にあるEvidenceの完全SHAを貼り付ける。新規の専用場所に入れる。

```bash
read -rp 'V第27回 Evidenceの固定SHA: ' V27_REF
mkdir -p "$HOME/pank-v27-evidence"
cd "$HOME/pank-v27-evidence"
git init -q
git remote get-url origin 2>/dev/null || git remote add origin https://github.com/wakairo/NewLang_Evidence.git
test "$(git remote get-url origin)" = https://github.com/wakairo/NewLang_Evidence.git
git sparse-checkout set v2568/audit26/pair v2568/audit27/owner-buffer
git fetch -q --depth 1 --filter=blob:none origin "$V27_REF"
git checkout -q --detach FETCH_HEAD
test "$(git rev-parse HEAD)" = "$V27_REF"
cd v2568/audit27/owner-buffer
```

## 2. ゼロ費用の確認

```bash
test -s "$HOME/pank-ledger.jsonl"
python3 owner.py plan
env -u PANK_PILOT_OPENAI_KEY python3 owner.py self-test
```

`Owner dry run passed; chargeable API calls: 0.` と、通算残額・期限を確認する。外へ送らず実験を再生する場合は、以下を先に実行する。既に同じCompilerの実行ファイルがあれば、最初の6行を省いてその絶対パスを最後の行に渡せる。

```bash
git init -q "$HOME/pank-v27-evidence/compiler"
git -C "$HOME/pank-v27-evidence/compiler" fetch -q --depth 1 https://github.com/wakairo/NewLang_Compiler.git c7881021ab61c7154c15f9a3f8b850da4ad28a8e
git -C "$HOME/pank-v27-evidence/compiler" checkout -q --detach FETCH_HEAD
test "$(git -C "$HOME/pank-v27-evidence/compiler" rev-parse HEAD)" = c7881021ab61c7154c15f9a3f8b850da4ad28a8e
cmake -S "$HOME/pank-v27-evidence/compiler" -B "$HOME/pank-v27-evidence/compiler-build" -DCMAKE_BUILD_TYPE=Release -DNEWLANG_FRONTEND_ONLY=ON -DCMAKE_C_COMPILER=gcc-14
cmake --build "$HOME/pank-v27-evidence/compiler-build" --target newlangc -j1
V27_OFFLINE=$(mktemp -d "$HOME/pank-v27-offline.XXXXXX")
python3 verify.py "$HOME/pank-v27-evidence/compiler-build/newlangc" "$V27_OFFLINE/results"
cat "$V27_OFFLINE/results/observations.json"
```

## 3. オーナーが一工程ずつ実行する

```bash
read -rsp '鍵: ' PANK_PILOT_OPENAI_KEY && export PANK_PILOT_OPENAI_KEY
printf '\n'
python3 owner.py maintain c
python3 owner.py maintain pank
python3 owner.py audit c
python3 owner.py audit pank
unset PANK_PILOT_OPENAI_KEY
```

`completed` の工程の次だけへ進む。監査へはその言語の変更前後の公開ソースと共通要求を渡す。維持担当の会話、他方の監査、試験の結果は渡さない。返答には発見した欠陥、確認済み要求、未確認要求、依存した根拠、追加監査の5項目を求める。候補の実行と監査所見の照合は、返却後に隔離して行う。

Ctrl+Cで中断し、鍵を解除してから同じ帳面と出力先で再開できる。完了済みの工程は再送されない。期限、予算、通信、拒否で停止したときは、実行結果と停止理由を返す。帳面を移し替えず上限を変更しない。

## 4. 返却する（鍵なし）

```bash
umask 077
ls "$HOME/pank-v27-private"
tar -C "$HOME/pank-v27-private" -czf "$HOME/pank-v27-private.tar.gz" .
```

`~/pank-v27-private.tar.gz` を同じプロジェクトのチャットに添付する。途中で止まった場合は生成できた結果と停止理由を返す。課金APIを使っていない先行実験の結果は別に固定した。 [先行結果](RESULT.md)
