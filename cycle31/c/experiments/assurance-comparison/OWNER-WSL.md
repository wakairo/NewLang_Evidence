# WSL Ubuntu 24の準備と鍵なし予行

Docker DesktopとWSL統合、またはUbuntu側のDockerデーモンが動く環境で、`docker info` のServer設定が表示されることを確認する。公開Evidenceのこの固定ディレクトリを `PANK_FIXTURE` に指定する。Cが別途渡す封印ファイルは公開Gitディレクトリの外に置く。開始前に公開するのは [封印ハッシュ](HOLDOUT.sha256)。準備と以下の鍵なし予行にはAPIキーが要らない。

```bash
export PANK_FIXTURE="$HOME/NewLang_Evidence/cycle31/c/experiments/assurance-comparison"
export PANK_SEAL="$HOME/pank-cycle31-sealed.json"
export PANK_INPUTS="$HOME/pank-cycle31-tool-inputs"
export PANK_SOURCE_REPO="$HOME/pank-cycle31-compiler"
export PANK_SOURCE_COMMIT=677dd17f97d34cbd6e2dc51e4d7571594906e103

mkdir -p "$PANK_INPUTS"
git init "$PANK_SOURCE_REPO"
git -C "$PANK_SOURCE_REPO" fetch --depth=1 https://github.com/wakairo/NewLang_Compiler.git "$PANK_SOURCE_COMMIT"
git -C "$PANK_SOURCE_REPO" archive --format=tar.gz "$PANK_SOURCE_COMMIT" > "$PANK_INPUTS/pank-source.tar.gz"
test "$(gzip -dc "$PANK_INPUTS/pank-source.tar.gz" | sha256sum | cut -d' ' -f1)" = "$(cat "$PANK_FIXTURE/PANK-SOURCE-TAR.sha256")"

curl --fail --location https://github.com/diffblue/cbmc/releases/download/cbmc-6.11.0/ubuntu-24.04-cbmc-6.11.0-Linux.deb -o "$PANK_INPUTS/cbmc.deb"
printf 'b3721aa541038384d7801ea3aeabbcddc3e8845ac8f1cbff637cf8dec7481ac8  %s\n' "$PANK_INPUTS/cbmc.deb" | sha256sum -c -
test "$(sha256sum "$PANK_SEAL" | cut -d' ' -f1)" = "$(cat "$PANK_FIXTURE/HOLDOUT.sha256")"

docker build --platform linux/amd64 --build-context "tool_inputs=$PANK_INPUTS" -t pank-assurance-cycle31:prep "$PANK_FIXTURE"
export PANK_IMAGE="$(docker image inspect pank-assurance-cycle31:prep --format '{{.Id}}')"
```

実際のDocker環境で鍵なしの一コマンド予行を実行する。

```bash
export PANK_MOCK_STATE="$HOME/pank-cycle31-assurance-mock"
python3 "$PANK_FIXTURE/broker.py" --mock --fixture "$PANK_FIXTURE" --image "$PANK_IMAGE" --state "$PANK_MOCK_STATE" --wallet "$PANK_MOCK_STATE/mock-wallet.jsonl" --seal "$PANK_SEAL" --pank-doc "$PANK_FIXTURE/PANK-EXCERPT.md" --archive "$HOME/pank-cycle31-assurance-mock.tar.gz"
```

12段階の確認、最後の封印採点、梱包が一度で進む。中断後は同じコマンドで再開できる。 `report.json` の4公開ゲートと封印結果を確認する。採点イメージを再構築してIDが変わった場合は、そのイメージを使った新しい予行の記録を残す。承認済みの有償実行では、確認済みのローカルイメージID、費用・期限と各固定ハッシュを承認書に紐付ける。

## 採点環境で中断したとき

`Grader infrastructure failed` と出たときは、試験の状態ディレクトリにある `worker.log` を確認する。有償実行時の例は以下。

```bash
find "$HOME/pank-cycle31/paid-state" -type f -name worker.log -print -exec tail -n 15 {} \;
```

Dockerのエラーを解消したら、同じ状態ディレクトリ、台帳、画像IDを指定して同じコマンドを再実行する。保存済み応答の要求ID・ハッシュと台帳を照合し、失敗した候補の採点から再開する。既に保存した応答をAPIへ再要求しない。最後の採点と集計が終わると結果アーカイブが生成される。
