# 2バンク索引の四倍規模で16件の独立監査を行う

CとPankの各4候補に、限定された事前検査の保証情報を示す条件と示さない条件で、別会話の監査を1回ずつ行う。計16件。gpt-6.1-terra medium、各要求の出力上限6,144トークン。固定予約例は計1.4184ドル、今回上限1.50ドル、既存通算18ドル、期限2026年12月31日JST末。確定額と上限は同じ既存帳面で管理する。各行が失敗したら次へ進まない。

前回までと同じ共有帳面を使う。前回の監査予約で応答待ちが残っている場合は、その状態を保持し、今回の要求を送る前に照合する。今回の作業ディレクトリ・結果ディレクトリ・返却物は、それぞれ四倍規模版専用のパスを使う。

## 1. 固定資料を取得する（鍵なし）

チャットまたは #2568 で案内したEvidenceの完全SHAを入れる。欠陥の評価用資料は、監査依頼に追加しない。

```bash
read -rp '四倍規模監査のEvidence固定SHA: ' V29_4X_REF
mkdir -p "$HOME/pank-v29-owner-audit-4x-evidence"
cd "$HOME/pank-v29-owner-audit-4x-evidence"
git init -q
git remote get-url origin 2>/dev/null || git remote add origin https://github.com/wakairo/NewLang_Evidence.git
test "$(git remote get-url origin)" = https://github.com/wakairo/NewLang_Evidence.git
git sparse-checkout set v2568/audit26/pair v2568/audit27/difficulty v2568/audit29/owner-audit-4x
git fetch -q --depth 1 --filter=blob:none origin "$V29_4X_REF"
git checkout -q --detach FETCH_HEAD
test "$(git rev-parse HEAD)" = "$V29_4X_REF"
cd v2568/audit29/owner-audit-4x
sha256sum -c SHA256SUMS
```

## 2. 鍵なしの事前確認

```bash
test -s "$HOME/pank-ledger.jsonl"
python3 owner.py plan
env -u PANK_PILOT_OPENAI_KEY python3 owner.py self-test
```

固定資料の指紋、予約例、順番、通算額と期限を確認する。帳面の残額が足りない場合は本番を始めない。偽応答で16件の処理、機械結果が監査に入らないこと、再送防止、梱包を確認する。`Chargeable API calls: 0.` が出たら、続けるかをオーナーが決める。

## 3. 本番をオーナーが一工程ずつ実行

```bash
read -rsp '鍵: ' PANK_PILOT_OPENAI_KEY && export PANK_PILOT_OPENAI_KEY
printf '\n'
python3 owner.py step 3 plain c
python3 owner.py step 1 evidence pank
python3 owner.py step 4 evidence c
python3 owner.py step 2 plain pank
python3 owner.py step 1 plain c
python3 owner.py step 4 plain pank
python3 owner.py step 2 evidence c
python3 owner.py step 3 evidence pank
python3 owner.py step 4 plain c
python3 owner.py step 2 evidence pank
python3 owner.py step 3 evidence c
python3 owner.py step 1 plain pank
python3 owner.py step 2 plain c
python3 owner.py step 3 plain pank
python3 owner.py step 1 evidence c
python3 owner.py step 4 evidence pank
unset PANK_PILOT_OPENAI_KEY
```

上のステップを一行ずつ実行し、当該行が `completed` になってから次へ進む。各行は1要求で、前の会話・他候補の結果・正解を送らない。途中に通信、拒否、上限、期限で止まったら、鍵を解除して手順4で返却する。完了済みや応答不明の予約済み工程は自動再送されない。帳面を移し替えず、残った予約を保持する。

## 4. 返却する（鍵なし）

```bash
python3 owner.py report
python3 owner.py pack
ls -l "$HOME/pank-v29-owner-audit-4x.tar.gz"
```

`~/pank-v29-owner-audit-4x.tar.gz` だけを同じプロジェクトのチャットに添付する。途中で止まれば、その時点の結果を返す。固定ソースはEvidenceで参照できる。個別応答の返却先はこのプロジェクトのチャット。 [機械検証](RESULT.md)
