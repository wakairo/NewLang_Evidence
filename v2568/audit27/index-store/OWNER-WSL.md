# 索引ストアの2変更をWSLから手動で流す

同じC/Pank基線から、課題1の占有済みタグを別キーに移す `put` と、課題2の既存2キーのタグを交換する変更を別々に行う。各課題はC/Pankの変更各1回、別会話の監査各1回。計8要求。課題1の候補は課題2に使わない。

モデルは `gpt-6.1-terra` medium、出力は各要求最大6,144トークン。今回上限は0.60ドル、既存の通算は18ドル、期限は2026年12月31日JST。鍵なしの `plan` は、固定した4資料での基線サイズの予約例を表示する。各本番要求は実際の候補サイズから送信前に再計算し、共通帳面で上限と期限を確認する。

## 1. 固定資料の取得（鍵なし）

下を上から一行ずつ進める。Cが #2568 またはチャットで案内したEvidenceの完全SHAを貼り、エラーが出た行で止める。

```bash
read -rp '索引ストア比較のEvidence固定SHA: ' V_INDEX_REF
mkdir -p "$HOME/pank-v27-index-evidence"
cd "$HOME/pank-v27-index-evidence"
git init -q
git remote get-url origin 2>/dev/null || git remote add origin https://github.com/wakairo/NewLang_Evidence.git
test "$(git remote get-url origin)" = https://github.com/wakairo/NewLang_Evidence.git
git sparse-checkout set v2568/audit26/pair v2568/audit27/difficulty v2568/audit27/index-store
git fetch -q --depth 1 --filter=blob:none origin "$V_INDEX_REF"
git checkout -q --detach FETCH_HEAD
test "$(git rev-parse HEAD)" = "$V_INDEX_REF"
cd v2568/audit27/index-store
```

## 2. 既存帳面・固定資料・道具の確認（鍵なし）

```bash
test -s "$HOME/pank-ledger.jsonl"
python3 owner.py plan
env -u PANK_PILOT_OPENAI_KEY python3 owner.py self-test
```

`plan` に資料指紋と固定の8行、予約例、帳面の現在額、期限が出る。自己試験は偽応答の8件を使い、課題と監査の独立、順番、完了後や通信不明時の再送防止、予算と期限、返却梱包を確かめる。`Chargeable API calls: 0.` を確認して進める。

## 3. 本番を一工程ずつ実行（オーナーのみ）

```bash
read -rsp '鍵: ' PANK_PILOT_OPENAI_KEY && export PANK_PILOT_OPENAI_KEY
printf '\n'
python3 owner.py step 1 maintain c
python3 owner.py step 1 maintain pank
python3 owner.py step 1 audit pank
python3 owner.py step 1 audit c
python3 owner.py step 2 maintain pank
python3 owner.py step 2 maintain c
python3 owner.py step 2 audit c
python3 owner.py step 2 audit pank
unset PANK_PILOT_OPENAI_KEY
```

一行が `completed` になったら次へ進む。監査は当該課題と当該言語の基線・変更候補だけを読み、発見した欠陥、確認済み要求、未確認要求、根拠、追加監査の5項目を返す。相手言語の結果、他課題の候補、作者との会話、機械オラクルは渡さない。

停止時は鍵を解除して結果を返却する。送信前にCtrl+Cで止めた工程は、同じ出力先と帳面で続けられる。完了済みの工程や、送信予約を入れたが応答を確定できなかった工程は再送されない。予約と停止理由は返却時の集計に残る。候補の機械確認は、返却後に別途隔離環境で行う。

## 4. 返却（鍵なし）

```bash
python3 owner.py report
python3 owner.py pack
ls -l "$HOME/pank-v27-index-store.tar.gz"
```

`~/pank-v27-index-store.tar.gz` だけを同じプロジェクトのチャットに添付する。途中で止まった場合は途中の結果と停止状態を梱包できる。既存のtarを保全して再梱包する場合は、別名を指定する。

```bash
python3 owner.py pack --archive "$HOME/pank-v27-index-store-update.tar.gz"
```

梱包には資料の指紋、集計、工程の結果と照合用SHA-256が入る。鍵と共通帳面は含まない。`transport_wall_seconds` は各工程の送信と応答・通信エラーまでの経過時間で、人手の作業や監査の時間とは分ける。候補と監査本文はプロジェクトのチャットで扱う。
