# 条件付きの索引変更を、CとPankで一組ずつ実装する

第29回に公開した四倍規模監査の16要求は停止。今回の最初の実行は、条件4つを使う同じ変更をCとPankでそれぞれ1回作る合計2要求。資料の取得、鍵なし確認、手動実行、返却の順に進める。CとPankへ互いの応答と参照実装を送らない。

## 1. 固定資料を取得する（鍵なし）

案内された40桁のEvidenceコミットを入力する。

```bash
read -rp '第30回のEvidence固定SHA: ' V30_REF
mkdir -p "$HOME/pank-v30-change-authoring-evidence"
cd "$HOME/pank-v30-change-authoring-evidence"
git init -q
git remote get-url origin 2>/dev/null || git remote add origin https://github.com/wakairo/NewLang_Evidence.git
test "$(git remote get-url origin)" = https://github.com/wakairo/NewLang_Evidence.git
git sparse-checkout set v2568/audit26/pair v2568/audit27/difficulty v2568/audit29/owner-audit-4x v2568/audit30/change-authoring
git fetch -q --depth 1 --filter=blob:none origin "$V30_REF"
git checkout -q --detach FETCH_HEAD
test "$(git rev-parse HEAD)" = "$V30_REF"
cd v2568/audit30/change-authoring
sha256sum -c SHA256SUMS
```

## 2. 事前確認（鍵なし）

```bash
test -s "$HOME/pank-ledger.jsonl"
env -u PANK_PILOT_OPENAI_KEY python3 owner.py plan
env -u PANK_PILOT_OPENAI_KEY python3 owner.py self-test
```

モデルはgpt-6.1-terra medium、最初の2要求の予約例は0.1682ドル。分岐後の最大8要求の予約例は0.6711ドル。今回の上限0.75ドル、既存通算18ドル、2026年12月31日JST末まで。共有帳面の残額と期限を確認する。鍵なし確認で両分岐の偽応答、再送防止、停止と返却を試す。

## 3. まずレベル4の一組を実行

行ごとに実行する。当該工程が completed になってから次へ進む。HTTPエラー、応答不明、期限または上限で止まった場合は、鍵を解除してその時点の結果を返す。

```bash
read -rsp 'APIキー: ' PANK_PILOT_OPENAI_KEY && export PANK_PILOT_OPENAI_KEY
printf '\n'
python3 owner.py step 4 c
python3 owner.py step 4 pank
unset PANK_PILOT_OPENAI_KEY
```

## 4. 返却する（鍵なし）

```bash
python3 owner.py report
python3 owner.py pack
ls -l "$HOME/pank-v30-change-authoring.tar.gz"
```

pank-v30-change-authoring.tar.gz をプロジェクトのチャットに添付する。結果に対して固定の機械検査を適用し、下の規則で次へ進む。返却物は固定資料の指紋と各結果を含み、同じ帳面と結果ディレクトリを継続利用する。2回目以降の pack には新しい --archive パスを指定し、以前の返却物を保存する。

| 機械検証の結果 | 次の手動操作 |
| --- | --- |
| レベル4で両言語が全通過 | レベル5を Pank、C の順 |
| レベル4で少なくとも片方が不通過 | レベル1を Pank、C の順 |
| レベル1で両方が全通過 | レベル2を Pank、C の順 |
| レベル2で両方が全通過 | レベル3を C、Pank の順 |

条件が決まった段階の同じ2行を使う。例えば、レベル5なら下記を一行ずつ実行し、鍵を解除して新しい返却物を作る。

```bash
read -rsp 'APIキー: ' PANK_PILOT_OPENAI_KEY && export PANK_PILOT_OPENAI_KEY
printf '\n'
python3 owner.py step 5 pank
python3 owner.py step 5 c
unset PANK_PILOT_OPENAI_KEY
python3 owner.py report
python3 owner.py pack --archive "$HOME/pank-v30-change-authoring-level5.tar.gz"
```

条件境界が見つかった場合、または両言語ともレベル5まで通った場合は、固定済みの呼出しはそこで終える。編集が適用不能または応答が不完全な場合は、機械検査の欠陥数へ入れず別に報告する。 [固定計画](PLAN.md)
