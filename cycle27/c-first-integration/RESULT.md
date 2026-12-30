# 先行差分を合わせた確認

ローカルの統合スナップショット `9ae0d1615c1adaa18ba1c6eb0d4d55d052a27511`、tree `68faf56d6ebde9f03676707be70148b0ca93928e` で、固定先行差分 `dfcf765` と `71cd44c`、開始の文書を統合。両差分が追加した `tests/p2557/holding.py` の同じ位置の回帰を両方残した。GCC14.2 Release frontend-onlyで既存Holdingと追加回帰を実行して成功。

[Track Mの固定対照](https://github.com/wakairo/NewLang_Evidence/tree/1262dcebdb18302bdf9ef4147f77d9d3fcee59fc/cycle27_m)を変更せず使った。10の原本及び異なる確保失敗の対照、06の原本及び旧値を取り出す対照は通常CHECKと名前付きC17に成功。受理した対照の独立オラクルは、最適化O0/O2と確保成否で20/20成功。修正済みのCHECKとC17の入口差はこの段階では残り、直接MATCH・実行時に決まる拒否返却・旧§18.1cも未採用の領域として保持する。 [通常入口](m-observed.log) · [実行](native.json)

この実測は同じC作業環境での統合確認。独立Fの判定や最終HEADの自然Fullには数えない。 [各元差分のF依頼](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8210066891)
