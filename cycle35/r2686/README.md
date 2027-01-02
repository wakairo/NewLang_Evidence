# 第35回 独立 Track R の証拠

[RELEASE](https://github.com/wakairo/NewLang_Compiler/issues/2686#issuecomment-8301157296) と
[判定](https://github.com/wakairo/NewLang_Compiler/issues/2686#issuecomment-8301592344) に対応する。

- 題1の開始版は `755ffe8b74492e5d4f9afc084d890b9df144df9f`。題1・題2の候補版は `0c034f17153df6db67f4aaa82728d7339e9bcda1`。
- `topic1/originals.tar` と `topic2/originals.tar` は登録時の原本アーカイブ。
  それぞれの SHA-256 は同じディレクトリの `originals.sha256` に記録している。
  `originals/` に同じ原本と、仕様節・期待結果を記した `oracle.json` がある。
- `prepare.py` は題ごとの決定的な生成器。乱数 seed は使用していない。
  観測対象は oracle に記録した両方のフラグ値と、確保失敗を注入する各試行番号。
- `measurement/*/run1/result.json` に入力ごとの各段階の判定と終了コードがある。
  各入力のディレクトリには実行引数、stdout、stderr、生成された C とヘッダーがある。
  ネイティブ実行ファイルと再生成可能なビルドオブジェクトは測定ログに含めていない。
- 候補版は GCC 14.2.0 でビルドした frontend-only 構成。題2は題1と同じ候補版バイナリーを使用した。
  通常実行、ASan、UBSan の各構成は生成された C に適用した。題2の開始版測定は RELEASE の対象外。
- ネイティブ実行の分母は oracle の正例。CHECK または C 生成で拒否された正例は、
  その先の測定には到達しない。負例は CHECK と C 生成まで。
- 集計は R 環境で `python3 /workspace/r2686/measurement/r35_summary.py` を実行し、
  得られた `r35_summary.json` と識別子ごとの診断を用いた。
- `MANIFEST.json` は、このディレクトリの各ファイルの相対パス、サイズ、SHA-256 を記録している。
