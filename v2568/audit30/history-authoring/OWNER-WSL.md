# 第30回の高難度・履歴試験

今回の実行はCとPankで同じ変更を1回ずつ書く2要求です。固定の資料指紋、同じ帳面、同じ期限を使います。前回のレベル4と5は終了済みです。

## 1. 固定版を取得

案内された40桁のEvidenceコミットを使います。

```bash
read -rp '履歴試験のEvidence固定SHA: ' HISTORY_REF
mkdir -p "$HOME/pank-v30-history-authoring-evidence"
cd "$HOME/pank-v30-history-authoring-evidence"
git init -q
git remote get-url origin 2>/dev/null || git remote add origin https://github.com/wakairo/NewLang_Evidence.git
test "$(git remote get-url origin)" = https://github.com/wakairo/NewLang_Evidence.git
git sparse-checkout set v2568/audit26/pair v2568/audit27/difficulty v2568/audit29/owner-audit-4x v2568/audit30/change-authoring v2568/audit30/history-authoring
git fetch -q --depth 1 --filter=blob:none origin "$HISTORY_REF"
git checkout -q --detach FETCH_HEAD
test "$(git rev-parse HEAD)" = "$HISTORY_REF"
cd v2568/audit30/history-authoring
sha256sum -c SHA256SUMS
```

## 2. 鍵なしで確認

```bash
test -s "$HOME/pank-ledger.jsonl"
env -u PANK_PILOT_OPENAI_KEY python3 owner.py plan
env -u PANK_PILOT_OPENAI_KEY python3 owner.py self-test
```

初回2件の予約例は計$0.201805、今回上限は$0.45、通算上限は$18です。期限は2026年12月31日JST末です。モデルは gpt-6.1-terra medium、出力は両言語とも8,192トークンを上限とします。鍵なし確認の末尾に Two fake requests と no chargeable API calls が出たら次へ進めます。

## 3. 最初の2件を手動で実行

一行ずつ実行し、Cが completed になったらPankを実行します。応答不明や期限・費用で止まった場合は、その時点の結果を返します。

```bash
read -rsp 'APIキー: ' PANK_PILOT_OPENAI_KEY && export PANK_PILOT_OPENAI_KEY
printf '\n'
python3 owner.py step c
python3 owner.py step pank
unset PANK_PILOT_OPENAI_KEY
```

## 4. 返却物を作成

```bash
python3 owner.py report
python3 owner.py pack
ls -l "$HOME/pank-v30-history-authoring.tar.gz"
```

pank-v30-history-authoring.tar.gz を、このプロジェクトのチャットに添付してください。1件で止まった場合も同じ返却物を使います。追加の1組が必要なときは別の固定版で案内します。 [事前の判定規則](PLAN.md)
