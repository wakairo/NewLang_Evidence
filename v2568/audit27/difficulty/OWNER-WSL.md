# 3段階のC/Pank比較をWSLから手動で流す

各段で同じ仕様の変更をCとPankに1回ずつ依頼し、別の会話で1回ずつ監査する。合計12要求。モデルは `gpt-6.1-terra` medium。1要求の出力上限は6,144トークン。今回の上限は0.60ドル、既存の通算上限は18ドル、期限は2026年12月31日JST。予備見込みは0.10〜0.35ドル。下の鍵なし事前確認で、固定資料を使った予約例と現在の帳面の額を表示する。各要求を送る直前にも、実際に送る資料の大きさから予約額を出し、上限と期限を確認する。

## 1. 固定資料を取得する（鍵なし）

下を一行ずつ実行し、止まった行があればそこで止める。Cがチャットまたは #2568 に記載したEvidenceの完全SHAを貼る。

```bash
read -rp '保証難度比較のEvidence固定SHA: ' V_DIFFICULTY_REF
mkdir -p "$HOME/pank-v27-difficulty-evidence"
cd "$HOME/pank-v27-difficulty-evidence"
git init -q
git remote get-url origin 2>/dev/null || git remote add origin https://github.com/wakairo/NewLang_Evidence.git
test "$(git remote get-url origin)" = https://github.com/wakairo/NewLang_Evidence.git
git sparse-checkout set v2568/audit26/pair v2568/audit27/difficulty
git fetch -q --depth 1 --filter=blob:none origin "$V_DIFFICULTY_REF"
git checkout -q --detach FETCH_HEAD
test "$(git rev-parse HEAD)" = "$V_DIFFICULTY_REF"
cd v2568/audit27/difficulty
```

## 2. 帳面と固定資料を確認する（鍵なし）

```bash
test -s "$HOME/pank-ledger.jsonl"
python3 owner.py plan
env -u PANK_PILOT_OPENAI_KEY python3 owner.py self-test
```

`plan` の固定資料SHA、12行の順番、期限と通算残額を確認する。自己試験は偽の相手で12件、独立した監査入力、保存済み工程の再送防止、中断・未確認・予算・期限による停止、結果の梱包を確認する。`Chargeable API calls: 0.` が出れば進める。機械オラクルでの候補実行はオーナーから返却を受けた後、コードを隔離して別途行う。

## 3. オーナーが本番を一行ずつ行う

```bash
read -rsp '鍵: ' PANK_PILOT_OPENAI_KEY && export PANK_PILOT_OPENAI_KEY
printf '\n'
python3 owner.py step 2 maintain pank
python3 owner.py step 2 maintain c
python3 owner.py step 2 audit c
python3 owner.py step 2 audit pank
python3 owner.py step 3 maintain c
python3 owner.py step 3 maintain pank
python3 owner.py step 3 audit pank
python3 owner.py step 3 audit c
python3 owner.py step 1 maintain pank
python3 owner.py step 1 maintain c
python3 owner.py step 1 audit c
python3 owner.py step 1 audit pank
unset PANK_PILOT_OPENAI_KEY
```

各行が `completed` になったら次へ進む。完了済みの行は再送されない。同じ段・言語の変更前ソース、共通要求、変更候補だけを、その言語の監査に渡す。別の段や相手言語の結果、作者との会話、機械オラクルは渡さない。監査には5項目の回答を求める。

- 通信、予算、期限、拒否停止したら、鍵を解除して手順4で返却する。
- Ctrl+Cで止めた場合にも鍵を解除する。送信前に止めた工程は同じ帳面で続けられる。送信予約があり応答を確定できなかった工程は再送しない。帳面の予約は保持し、実行済みの工程と停止状態を返す。

## 4. 返却する（鍵なし）

```bash
python3 owner.py report
python3 owner.py pack
ls -l "$HOME/pank-v27-difficulty.tar.gz"
```

`~/pank-v27-difficulty.tar.gz` だけを同じプロジェクトのチャットに添付する。完了しなかった場合も `pack` は得られた結果と各工程の状態をまとめる。既に違う時点のアーカイブを作った場合は、既存品を保全し、新しい名前を指定する。

```bash
python3 owner.py pack --archive "$HOME/pank-v27-difficulty-update.tar.gz"
```

各工程の `transport_wall_seconds` はAPI要求の送信から応答または通信エラーまでの秒数で、ネットワーク待ちを含む。人の監査時間は別途測る。梱包対象は固定資料の指紋、集計、工程ごとの結果に限る。鍵と既存の共通帳面は返却アーカイブに入らない。候補・監査の本文はプロジェクトのチャットだけで共有する。
