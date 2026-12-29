# 第23回 C · 所有者入り積の組み直しcontinue修正版

#2630 HEAD `0c37dfa921fb46b129a5527a30c63719168f0b2b`、tree `e195562450c03191ed10649228ffbf0c73ebf5d6`。同じ修復差分のP原本は [固定したEvidence](https://github.com/wakairo/NewLang_Evidence/tree/8a626630d88b887a6805ba2722a5a1b5e757cef2/cycle23/p-conformance/owner-raw-break)。

初回候補のBreakは、外側placeと同じ実Domainを照合する一方、通常のraw内容の合流を迂回していた。修正版は `join_copy_changes` を共通で使い、退出値を受け取る前にraw内容を既存の規則で合流する。旧候補の証拠は同枝の別ディレクトリに保全。

固定HEADのGCC 14 Release frontend-only。既存loop、公開規範例、配列交換、所有者continueの焦点CTestは7/7。通常の所有者原本と書込み正例に既存p694を使い、host確保故障1,406＋2,253、名前付き出力のstage/commit障害で旧出力を保全し、正常実行へ回復した。 [F再開の対象](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8177003603)

先行main相当の #2629 と #2630 修正版で、同じ公開原本G07/V07/S30が通常CHECK／C17と厳格GCC O2のnativeに成功し、B19は両入口で旧診断を維持。比較は試験の合否・診断・実行を対象とし、同時に行った別作業の影響を受ける経過時間を速度比較に使わない。
