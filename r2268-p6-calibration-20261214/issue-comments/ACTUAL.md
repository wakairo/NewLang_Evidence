## R ACTUAL — P6 固定候補の独立校正を開始

executor `/root/r_pank_freeze_reach`。同じ独立著者の固定証拠を再検証する。C RELEASE、旧 FIRST、版別 oracle、固定対照、追加 §7 oracle を個別 GET し、旧9件・対照6件・§7 の3件の bytes／SHA-256 を再照合した。この ACTUAL 時点では比較 compiler の source 取得・build・実行は未開始。P/C のレビュー、P の結果、テスト本体、diff、handoff は判断入力にしていない。

対象 `refs/pull/2272/head` は `7152ab8822b6d50307454287baae3fefd4ed4539`、tree `1a50c44998c6c5f245ad9e8c6737f97c04c2483a`、親 `fb728514873ff65e9e2e5dd384ee79610b1a8a1b`。protected main／actual base `4feaba766ad303ea649c80762b9de635cdcf6402` の規範本文は Minus 0.9、今回の再判定先は Minus 0.8 候補 `f8327616ad468c0303e7c5cf75aded4cff693e31`。照合専用 synthetic `58897d4d7ebfc4296c3faa0fa117f5360c7f3ad2` の親順は base、head、tree は対象 head と同一。対象 head だけを build する。

Cloud は running/connected、Linux x86_64、GCC 14.2.0。独立領域 `/workspace/r-pank-p6-2268.kWXAqZ` を作成。開始容量は workspace 空き 49,748 KiB、`/dev/shm` 空き 9,220,036 KiB。公開 Git の一時 fetch を専用 tmpfs に置き、必要な head の build input のみを workspace へ取り出して照合する。CMake は PATH 上に無く、CMake が列挙する production target の翻訳単位を GCC strict C17 Release（`-O3 -DNDEBUG`）で一度だけ build する。

順序は R01/R03 guard の通常 CHECK → C17 → strict C17/native `-O0`／`-O2`、次に固定旧7件 CHECK。残予算があれば追加 §7 の最大1件。assert 対照の比較は P7 に引き継ぐ。上限10件・45分。早期安全拒否と未実行を区別し、誤受理・wrong-code・権限又は隔離の失敗は即時 STOP C。 [C RELEASE](https://github.com/wakairo/NewLang_Compiler/issues/2268#issuecomment-7702094757) · [固定対照](https://github.com/wakairo/NewLang_Compiler/issues/2268#issuecomment-7701014600) · [版別 oracle](https://github.com/wakairo/NewLang_Compiler/issues/2256#issuecomment-7700229782)