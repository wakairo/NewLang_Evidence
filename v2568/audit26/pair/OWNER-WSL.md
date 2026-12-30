# V第26回の1組を流す手順

対象はCとPankで同じ4要素表を変更し、別の会話でそれぞれ再監査する1組。入力は本ディレクトリの `fixed.c`、`fixed.nl` と `CONTRACT.md`。Terraの私有カードは不要。モデルは `gpt-6.1-terra`、medium、1工程の出力は最大4,096トークン。内部見積は4工程で約0.03–0.07ドル、同梱の例で予約合計0.1108ドル。V26段の上限は0.50ドル、既存帳面の通算18ドルと期限2026年12月31日JSTは既存のまま。実行直前に以下の帳面を正として残額を確認する。

## 1. 固定版を取得する（鍵なし）

毎回使うのは専用の空の場所。Cがチャットまたは #2568 で指定したEvidenceの完全SHAを貼り付け、下を一行ずつ進める。各行で止まった場合はその行の結果を返す。

```bash
read -rp 'V第26回のEvidence固定SHA: ' V26_REF
mkdir -p "$HOME/pank-v26-evidence"
cd "$HOME/pank-v26-evidence"
git init -q
git remote get-url origin 2>/dev/null || git remote add origin https://github.com/wakairo/NewLang_Evidence.git
test "$(git remote get-url origin)" = https://github.com/wakairo/NewLang_Evidence.git
git sparse-checkout set v2568
git fetch -q --depth 1 --filter=blob:none origin "$V26_REF"
git checkout -q --detach FETCH_HEAD
test "$(git rev-parse HEAD)" = "$V26_REF"
cd v2568/audit26/pair
```

## 2. 鍵なしで確認する

```bash
test -s "$HOME/pank-ledger.jsonl"
python3 owner.py plan
env -u PANK_PILOT_OPENAI_KEY python3 owner.py self-test
```

表示に `Owner dry run passed; chargeable API calls: 0.` があり、通算の残額と期限が合っていれば進む。偽応答で完了の保存、帳面への記入、完了済み工程の再送防止を確認する。小対照の実行も確認する場合は、このリポジトリの外にあるCompilerを指定する。比較の固定Compilerは `569d7452c85284e4d437b567eda9417f9938abb8`。

```bash
read -rp '固定newlangcの絶対パス: ' V26_COMPILER
V26_OFFLINE=$(mktemp -d "$HOME/pank-v26-offline.XXXXXX")
python3 verify.py "$V26_COMPILER" "$V26_OFFLINE/one-pair"
cat "$V26_OFFLINE/one-pair/result.json"
```

## 3. 本番はオーナーが一工程ずつ実行する

```bash
read -rsp '鍵: ' PANK_PILOT_OPENAI_KEY && export PANK_PILOT_OPENAI_KEY
printf '\n'
python3 owner.py maintain c
python3 owner.py maintain pank
python3 owner.py audit c
python3 owner.py audit pank
unset PANK_PILOT_OPENAI_KEY
```

`completed` のときだけ次の行へ進む。各行が1回のAPI要求。再監査はその言語の変更前後のソースだけを受け取る。変更担当の会話、他方の言語の所見、正解は渡さない。候補と所見は私有の出力先に書き、候補コードを自動実行しない。Cが返却後、安全に隔離して機械的な判定と照合する。

Ctrl+Cで中断したら鍵を解除し、同じ帳面と出力先で最初の未完了行から再開できる。完了済みの行を打っても再送しない。通信不明や中断の呼出しは通算に予約が残る。期限・予算・モデル拒否・HTTPエラーでは停止理由を返し、帳面と上限は変えない。鍵、私有の出力と帳面はIssueへ貼らない。

## 4. 結果を返す（鍵なし）

```bash
umask 077
ls "$HOME/pank-v26-private"
tar -C "$HOME/pank-v26-private" -czf "$HOME/pank-v26-private.tar.gz" .
```

`~/pank-v26-private.tar.gz` だけをプロジェクトのチャットに添付。4工程が終わらなかった場合も、あるファイルと停止理由を返す。全数を実行した自作対照、APIによる候補変更、独立再監査の結果は、集計でそれぞれの根拠を示す。 [オフライン結果](RESULT.md)
