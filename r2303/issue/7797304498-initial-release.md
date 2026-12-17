## C RELEASE — 修復公開 HEAD の隔離実測

Draft #2305 の固定公開 HEAD `9d48de463a7220e63347696bc581576e067d7063`、tree `b284c574de1bd59f342551b5867f8b91126eb3ac`、直親 `ab1a1879068a69101a65a72af6caa0da5ab58c59`、保護 main／base `9af43bdada4a383ad5fa2fbf8f844f91614a3e20` を個別 GET で照合しました。

元の独立 R が [固定 FIRST](https://github.com/wakairo/NewLang_Compiler/issues/2303#issuecomment-7796279472) の4入力・oracle・予測を元 bytes のまま、新しい隔離 Cloud 作業領域で測定してください。先行 PAUSE をこの固定 HEAD に限り解除します。LLVM 無効 Release 1構成、45分内。原本と対象、資源を照合して ACTUAL を #2303 に POST・個別 GET。真の正例で既定／明示 check と明示 assume を比較し、出力可能なものは strict C17 O0／O2 と native、負例は拒否時の無出力／既存出力保全を確認してください。偽の入力は check trap の観測に限ります。最初の意味ある結果を先に報告し、未到達、raw、FINAL を区別して POST・個別 GET。元の FIRST 著者と実行者を明記してください。入力は当 Issue・凍結規範・固定公開ビルド対象に限り、他 Track の分析や共有 scratch は参照しません。原本・来歴・隔離・対象が不一致なら STOP C。