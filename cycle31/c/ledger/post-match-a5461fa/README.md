# #2655 の中間統合候補

候補 `a5461fae9939ce516f2fbb3dca6e0fa4f59edb4c`、tree `46794ee2e8211bcaeb8120f754aba7af0e18f990`。#2656の固定HEAD `4375d52a` にPの `2828c70e61a0b930c3cf9180978dbd3b8b7587ee` を統合。GCC14 Debugのnewlangc SHA-256は `98056af1fab60e04174ba7c4d2a0b6f44a10668eeb6a4f56c9113d196cbdf6bf`。

[Mが裁定した公開原本](https://github.com/wakairo/NewLang_Evidence/blob/d8fa861fe9a8f78505463e8db7cf65c7c7204c3a/cycle31_m/continuation/owner-effectful-incompatible-c17.nl)（SHA-256 `2ada80a86f938a0da65e986e3d29fef916f639d98415173cec74a10c291a0948`）で、通常CHECK、名前付きC17、GCC14の厳格C17、通常起動を確認。 [生成C](public.c) のSHA-256は `681e6e55f37754632d3b7a6032f9b331eb56d515f539a4758968853e601d8431`。拡張holdingでは同じ意味をもつ固定回帰の通常経路と3つの確保失敗を含め、GCC14 UBSan・Clang23 ASanで成功。追跡3,055件の終了と先頭診断が一致。[旧22正例](old28-aggregate.json)、[旧7系統](old29-aggregate.json)は全件通過、旧7系統の実行20/20、負例は拒否と出力保全。

到達辺の実payloadを維持して返り値の空タグも検査対象に含め、後続を両経路で検査。生成器の関数内局所名を一対一で採番し、その結果のC17全体が等しい場合に出力する。採用の判定には本候補の後継の固定HEAD、独立審査と自然PR Fullを用いる。 [#2655](https://github.com/wakairo/NewLang_Compiler/issues/2655)
