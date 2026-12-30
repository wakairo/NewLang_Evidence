# 探索方式を揃えた第27回のTerra対照

基線 `c7881021ab61c7154c15f9a3f8b850da4ad28a8e`、Release frontend-only、GCC 14.2.0（CLI SHA-256 `ab32d594624df938718b47aa0c70e0b37a13c70dbfb52cb3ecaad369a725879e`）。助言のPank `hash.nl` は第21回RのG10由来、`scan.nl` は先頭から探索しhashの事前比較を省く2行の対照。両版を通常CHECKし、`--contracts=check --emit-c-library` で名前付きCを生成した。 [固定のPank入力](https://github.com/wakairo/NewLang_Evidence/tree/608e9dc2d49c54ebcb0364cfce885d2bd3e151ad/advisor-probes/compiler-c7881021/terra-scaling)

共通の入力生成・呼出しコードで、100／1,000／10,000種類のpathnameを順番に2回ずつ含むログを処理する。Cの対照も同じ単語境界・数値検査・固定ハッシュ・線形probing・比較を採用し、同じABIでユニークなpath数を照合した。イベント数は両言語を `-O2 -finstrument-functions -fno-inline -fno-ipa-cp -fno-ipa-sra` で構成。固定した生成Cの `nl_fn_16` と `nl_fn_22` は、それぞれCの `find_place`、`path_is` に対応する。入力ごとのlookup回数・path照合回数・正しいpath数は両言語で全部一致。別ビルドの無計装 `-O2` でCPU時間各7回を記録した。 [C対照](reference.c) · [共通入力](compare-driver.c) · [集計](summary.tsv) · [生の計時](timed.tsv)

| 方法 | 1,000→10,000種類 | path照合回数 C/Pank共通 | 10,000種類の総計装呼出し C / Pank | 10,000種類のCPU時間中央値 C / Pank |
| --- | --- | --- | ---: | ---: |
| ハッシュで開始位置を選ぶ | 総呼出し約10倍 | 1,000→10,000 | 500,002 / 500,009 | 1.134 / 2.255 ms |
| 毎回先頭から探索 | 総呼出し約98倍 | 1,000,000→100,000,000 | 200,480,002 / 200,480,009 | 277.165 / 475.589 ms |

- **選んだ方式の影響。** Terra X/Yの保存済み試行には比較関数をループで反復する形が最初のコンパイラ拒否より前からあり、効率的な方式を実装して拒否されてから切り替えた記録は確認できなかった。選定理由や未保存の案は、保存資料からは判定できない。 [時系列](https://github.com/wakairo/NewLang_Evidence/blob/d932c9b57bf8730ea5766f86c934fabfb3f8fd9a/v2568/audit27/terra-history/RESULT.md)
- **仕様・証明の制約。** G10由来のハッシュ表は同じCompilerの通常検査とC17出力を通った。この種類の効率的な探索を現行Pankで表せる実例。Terra X/Yのそれぞれの要求に対する全方式の書きやすさは未測定。
- **生成コード等の差。** 同じ方式ではlookupとpath照合の回数は完全一致し、総計装呼出しの差はこの3規模でどちらの方式も+7回だった。一方、同じ方式の無計装時間には大入力で約1.7〜2.0倍の差があった。この測定には表現・生成コード・GCC最適化の差が含まれる。層別の原因を特定する測定ではない。照合回数の約100倍という伸びは、両言語で先頭探索を選んだ時に再現した。

Pankの原本と助言のdriverのSHAは `upstream.sha256`。元のアーカイブ、自動編集ログ、Terra途中版はこの公開記録に含まない。
