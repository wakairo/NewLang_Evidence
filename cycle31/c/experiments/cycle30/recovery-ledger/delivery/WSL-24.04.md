# WSL Ubuntu 24.04で公開判定まで進める

Ubuntu側のホームディレクトリで作業します。既存のキット、`$HOME/pank-ledger.jsonl` と `$HOME/pank-v30-recovery-ledger-private` を使えば、送信済みの候補から再開できます。`wsl-public.py` は追加の補助ファイルです。キットに含まれる `owner.py` や試験のフィクスチャはそのまま使います。

## 準備済みなら残りを自動実行する

`wsl-auto.py` をUbuntu側の `$HOME/wsl-auto.py` に保存し、`PANK_PILOT_OPENAI_KEY` をエクスポート済みのターミナルで実行します。

```bash
python3 "$HOME/wsl-auto.py"
```

最初に公開判定待ちを処理します。その後、既存の `owner.py` が示す順番で1件ずつ送信し、公開判定と取り込みを繰り返します。鍵を渡すのは送信プロセスだけです。別のターミナルで設定した鍵は、そのターミナルで再設定します。既定と異なる場所のキットやコンパイラを使う場合は `--kit`、`--compiler` で指定します。

```bash
python3 "$HOME/wsl-auto.py" \
  --kit "$HOME/pank-v30-recovery-kit/v2568/audit30/recovery-ledger" \
  --compiler "$PANK_RECOVERY_COMPILER"
```

進める回がなくなると `$HOME/pank-v30-recovery-ledger-final.tar.gz` を作成します。同名の別内容がある場合は番号を付けた保存先を表示します。最後に表示されたアーカイブだけを添付してください。Ctrl+Cでは送信中の1件の記録を待って停止します。再開時は同じコマンドを使います。応答が未確定の場合は既存の予約を保持し、追加送信を停止します。

## 1. 準備は初回だけ

WindowsのPowerShellで `wsl -l -v` を実行し、Ubuntuが WSL 2 として動いていることを確認します。以降のコマンドはUbuntuのターミナルで実行します。

```bash
sudo apt update
sudo apt install -y python3 git ca-certificates build-essential gcc-14 cmake bubblewrap
gcc-14 -dumpfullversion
cmake --version | head -n 1
```

固定frontendのビルドにはGCC 14.2以上、CMake 3.28以上4.0未満を使います。`gcc-14` の候補が出ない場合は、Ubuntuの `universe` が有効か確認して `sudo apt update` をやり直してください。

`wsl-public.py` をUbuntu側の `$HOME/wsl-public.py` に保存してください。キットを展開済みなら既存のディレクトリに移動します。まだ展開していなければ、キットを `$HOME` に置いて次を実行します。

```bash
mkdir -p "$HOME/pank-v30-recovery-kit"
tar -xzf "$HOME/pank-v30-recovery-ledger-kit.tar.gz" -C "$HOME/pank-v30-recovery-kit"
```

```bash
cd "$HOME/pank-v30-recovery-kit"
sha256sum -c SHA256SUMS
cd v2568/audit30/recovery-ledger
env -u PANK_PILOT_OPENAI_KEY python3 self_test.py
env -u PANK_PILOT_OPENAI_KEY python3 owner.py report
```

## 2. 固定Pankのビルドを用意する

前回の固定コミット `e165edcdaee105632f821ff88d74baec78dddc5b` から作ったfrontendがあれば、その `newlangc` を使えます。例えば以前の手順どおりの場所なら次の設定です。

```bash
export PANK_RECOVERY_COMPILER="$HOME/pank-v30-checkpoint-compiler/build-frontend/newlangc"
```

固定ビルドがなければ、専用ディレクトリに作ります。このブロックは新規構築時に一度実行します。

```bash
PANK_RECOVERY_REF=e165edcdaee105632f821ff88d74baec78dddc5b
PANK_RECOVERY_DIR="$HOME/pank-v30-recovery-compiler"
git init "$PANK_RECOVERY_DIR"
git -C "$PANK_RECOVERY_DIR" fetch --no-tags --depth 1 https://github.com/wakairo/NewLang_Compiler.git "$PANK_RECOVERY_REF" &&
git -C "$PANK_RECOVERY_DIR" checkout --detach "$PANK_RECOVERY_REF" &&
test "$(git -C "$PANK_RECOVERY_DIR" rev-parse HEAD)" = "$PANK_RECOVERY_REF" &&
cmake -S "$PANK_RECOVERY_DIR" -B "$PANK_RECOVERY_DIR/build-frontend" \
  -DCMAKE_C_COMPILER=/usr/bin/gcc-14 -DCMAKE_BUILD_TYPE=Debug -DNEWLANG_FRONTEND_ONLY=ON &&
cmake --build "$PANK_RECOVERY_DIR/build-frontend" --target newlangc --parallel 2 &&
export PANK_RECOVERY_COMPILER="$PANK_RECOVERY_DIR/build-frontend/newlangc"
```

実際の公開判定と同じ隔離・コンパイル経路を、同梱のスターターで確認します。これにより、APIを使う前に `bwrap`、GCC 14、Pank、サニタイザをまとめて確認できます。スターターの課題得点はここでは判定しません。

```bash
unset PANK_PILOT_OPENAI_KEY
python3 "$HOME/wsl-public.py" --check
```

両言語の確認メッセージが出れば準備完了です。`PANK_RECOVERY_COMPILER` はこのターミナルで引き継がれます。新規構築の既定パス以外を使う場合、ターミナルを開き直したら再度 `export` します。

### `bwrap` が名前空間を作れない場合

まず `wsl -l -v` で WSL 2 を確認し、必要なら PowerShell の `wsl --update` でWSLを更新します。Ubuntuのカーネルログに `/usr/bin/bwrap` の `userns_create` に対する AppArmor の `DENIED` が出ている場合は、Ubuntu管理者が既存のプロファイルを確認し、Ubuntuの手順に従って `/usr/bin/bwrap` に限って `userns,` を許可します。変更後は鍵なしの `--check` を再実行します。 [Ubuntu 24.04のAppArmor手順](https://documentation.ubuntu.com/release-notes/24.04/)

```bash
sudo journalctl -k -n 100 | grep -E 'apparmor="DENIED"|userns_create|bwrap'
```

## 3. 送信済みの回は手元で公開判定する

次のコマンドは、`waiting_for_public_grade` にある言語と回数を読み、公開判定、結果ファイルの保存、`import-feedback`、`report` まで実行します。公開判定済みの回は飛ばします。途中で止まった場合は同じコマンドを再実行します。保存済みの判定ファイルは、候補とフィクスチャの照合を経て取り込まれます。

```bash
unset PANK_PILOT_OPENAI_KEY
python3 "$HOME/wsl-public.py"
```

## 4. 次の1件を送り、同じコマンドで公開判定する

`report` の `next.command` が `python3 owner.py step pank` のときの例です。Cが表示された回は `step c` に置き換えます。送信直後に鍵を解除して、同じUbuntu内で公開判定を行います。

```bash
read -rsp 'APIキー: ' PANK_PILOT_OPENAI_KEY && export PANK_PILOT_OPENAI_KEY
printf '\n'
python3 owner.py step pank
unset PANK_PILOT_OPENAI_KEY
python3 "$HOME/wsl-public.py"
```

以降も `next.command` に表示された1件を送信し、`wsl-public.py` で採点します。補助ファイルは公開判定専用で、APIへの送信は `owner.py step` の行で行われます。`next` が空でも `waiting_for_public_grade` に候補が残っていれば、先に `wsl-public.py` を実行します。`pending_or_limit` に `unsettled reservation or incomplete local reply` が出た場合は、送信や帳面の初期化を止め、その状態を保持します。

## 5. 最終アーカイブだけ返す

公開判定が揃い、残予算または期限で進めなくなったら、最終分だけをこのチャットへ添付してください。封印試験と独立レビューは受け取り後に行います。

```bash
unset PANK_PILOT_OPENAI_KEY
python3 owner.py report
python3 owner.py pack --archive "$HOME/pank-v30-recovery-ledger-final.tar.gz"
```
