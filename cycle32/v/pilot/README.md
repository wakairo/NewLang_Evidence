# 第32回 C/Pank パイロット

初版はF1〜F4を一括提示し、同じ書き手の候補と証拠を固定してから変更を一度だけ開示する。
C・Pankとも1組、計4段階。機能採点は初版85点、変更後100点。独立採点のためのソース先読み用と
証拠先読み用の二つの提出束を自動生成する。正式な保証の範囲と確認費用は、二名の別担当による照合後に
確定する。実行結果や著者の自己申告から機械検査済みの保証を自動認定しない。
[基線の設計書](https://github.com/wakairo/NewLang_Evidence/blob/55d3547a1fe5bc1909dfd6daefedc3d7b45472f1/cycle32/v/ASSURANCE-COMPARISON-DESIGN.md) · [準備証跡とUbuntu 24.04の鍵なし実行](preparation/README.md)

- [出題仕様](TASK.md) はF1〜F4の著者向け正本。F5はオーナーに別途渡す封印ファイルの本文。
- [採点器](grade.py) と [オラクル](oracle.py) は、機能点、依存欠落、直接不一致、ビルドでの観測不能を記録。
  安全性拒否が正当だったかは [独立採点](AUDIT.md) で診断と根拠を照合する。
- [Dockerfile](Dockerfile) はUbuntuの固定スナップショット、GCC 14、固定Pank、CBMC、Why3/Z3、Lean 4を記録。
  [準備プログラム](prepare.py) は別のFrama-Cイメージも固定する。Frama-CのWPとEvaは、Ubuntu配布版のWPが欠けていたため固定OCIの公式33.0で確認する。
  C・Pankには同じ二つの固定環境を提供する。Alt-Ergoは選定したUbuntu 24.04のアーカイブにamd64パッケージがなく、
  今回はWhy3のソルバーをZ3に固定する。VeriFastは今回の固定イメージの対象外。
  NewLang_FormalProofは固定ソースを参照用に同梱する。全MathlibビルドやHeapArrayの完全モデルを前提にしない。

## WSL Ubuntu 24.04での準備

Linux側のホームディレクトリを使う。ホストでGit、Python 3.12以上、curl、Docker（BuildKit対応）を利用できることを確認する。
DockerのビルドキャッシュとLean、Frama-C公式イメージの展開に空き容量を確保する。
既存cloneを使う場合は同じ参照をfetchする。以下は新しい作業ディレクトリを使う例。

```bash
mkdir -p "$HOME/pank-cycle32-pilot"
cd "$HOME/pank-cycle32-pilot"

git clone --no-checkout https://github.com/wakairo/NewLang_Evidence.git evidence
git -C evidence fetch origin archive/cycle32-v
git -C evidence switch --detach FETCH_HEAD

git clone --no-checkout https://github.com/wakairo/NewLang_Compiler.git compiler
git -C compiler fetch origin tag compiler-minus-0.7
git -C compiler rev-parse 'compiler-minus-0.7^{commit}'

git clone --no-checkout https://github.com/wakairo/NewLang_FormalProof.git formal
git -C formal fetch origin 4a293a94e3d2028b92902f87e0d197b66467ac23
```

Pankの表示は `e32956140c001e4dcfa0234479d8ddaab4a70ba9` を照合する。封印ファイル
`pank-cycle32-pilot-sealed.json` は作業ディレクトリ直下に置く。著者用リポジトリやDockerビルドコンテキストには
置かない。次は依存の準備、Docker構築、コンパイラ・検証器の鍵なし確認とログ保存を行う。

```bash
python3 evidence/cycle32/v/pilot/prepare.py \
  --compiler compiler --formal formal --cache tool-cache \
  --out preparation --image pank-cycle32-pilot:prepared
```

準備出力の `manifest.json` で `paid_readiness` を確認する。Git archiveからのPank再構築、Dockerローカルconfigと
layer、公開例、ツールの成否、対応するコマンドと原ログを保存する。OCIレジストリに配布する際は、レジストリ側
manifest digestとDockerローカルconfig IDの対応も保存する。Gitにはイメージ本体を入れない。
GHCRへの登録がない場合も、Dockerfile・固定入力とその実測ハッシュから再構築できる。再構築でdigestが変わった
イメージは同じものと見なさず、較正の結果と合わせて記録する。HTTPSの組織内CAが必要な環境だけ
`--apt-ca /path/to/combined-ca-bundle.pem` を準備時に指定する。

準備完了後、承認対象の組合せを表示する。これは鍵を使用しない。

```bash
python3 evidence/cycle32/v/pilot/pilot.py identify \
  --image pank-cycle32-pilot:prepared --preparation preparation \
  --seal pank-cycle32-pilot-sealed.json
```

有償条件が確定したら `authorization.json` に、上の固定情報、実際のモデルID・適用単価、その根拠、
段階ごとの等しい上限、通算上限、期限を記入して承認を反映する。
[`authorization.example.json`](authorization.example.json) は未承認の雛形。
$0.50×4段階は設計の見積もりで、単価と最低予約を照合してから確定する。既存の `$HOME/pank-ledger.jsonl`
を継続使用する。異なる財布で通算上限をリセットしない。

## 準備と承認後のワンコマンド

事前に既存のAPIキーをシェルの `PANK_PILOT_OPENAI_KEY` 環境変数へ設定しておく。

```bash
python3 evidence/cycle32/v/pilot/pilot.py run \
  --image pank-cycle32-pilot:prepared \
  --preparation preparation --seal pank-cycle32-pilot-sealed.json \
  --authorization authorization.json --wallet "$HOME/pank-ledger.jsonl" \
  --state paid-run
```

著者側の4段階、公開・封印の機能採点、ログと再現パッケージの保存を一度に行う。
終了したら `paid-run/pilot-result.tar.gz` を主催者へ添付で渡す。独立採点者にはそれぞれ
`paid-run/code-first.tar.gz`、`paid-run/evidence-first.tar.gz` を使う。
候補の変更・ツール終了・送受信・費用を保存する。中断からは同じコマンド、同じstateと財布で続行する。
未確定のAPI送信がある場合や承認期限を過ぎた場合は、候補とログを残す。未確認リクエストを自動再送しない。
著者の停止申請又は予約枠不足で次段階へ進み、ツール枠の消費はツールだけを止める。公開チェック通過を告げて
強制終了させない。封印の得点は全著者段階が固定されたあとにのみ確定する。

過去の `--publish-from evidence` 付き実行がGitHub認証で止まった場合も、`paid-run/pilot-result.tar.gz` は
pushより前に生成される。作成済みのファイルをそのまま添付すれば受け渡せる。
採点や梱包からの再開が必要な場合は、その実行時に固定したチェックアウトを使い、`--publish-from evidence` を
外して同じ作業ディレクトリと台帳で再開する。

## 受領側での公開

主催者が受領したアーカイブを元の承認書と照合し、Evidenceの専用ブランチに保存する。
この操作では主催者のGitHub資格情報を使う。

```bash
python3 evidence/cycle32/v/pilot/replay.py pilot-result.tar.gz \
  --authorization authorization.json --publish-from evidence
```

保存前に収納ファイルの指紋と封印を検証し、資格情報らしい文字列を確認する。
準備中の失敗例や未確認期間の記録は、公開可能なものを準備記録に併記する。

## 鍵なしの復元

```bash
python3 evidence/cycle32/v/pilot/replay.py paid-run/pilot-result.tar.gz
python3 evidence/cycle32/v/pilot/replay.py paid-run/pilot-result.tar.gz \
  --image pank-cycle32-pilot:prepared
```

1行目は保存内容の照合、2行目は最終候補の機械再採点。どちらも追加API費用は発生しない。
同じ手順で観測は再現できても、手書き証明の妥当性や実ソースとの対応は独立採点記録を用いて再確認する。
