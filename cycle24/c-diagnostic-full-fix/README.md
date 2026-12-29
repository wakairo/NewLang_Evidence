# 第24回の実 main Full で発見した診断期待値の修復

| 対象 | 固定値 |
| --- | --- |
| 最初に失敗した実 `main` | `27111f448b86ae82852fa2e31ecaaccdcde38d2b` |
| 修復PR #2636 の head | `99342e65b241b1c3fcce623108d32b525da5f7b4` |
| 修復PRの合成コミット | `81e5678fc5afc1fa647213fd5d1986606de661e1` |
| headと合成のtree | `32223d1aab4bf528fd7b4082a17ee4413bfdee5e` |

最初の実 `main` の Production f2 は `p2362_arithmetic_call_diagnostic.integration` で失敗した。拒否の終了値、stdoutなし、算術の位置・コード・旧本文は一致した。追加された二行の範囲注記が旧期待値に無かった。 [元のActionsログ](https://github.com/wakairo/NewLang_Compiler/actions/runs/52511603646/job/162458486756)

修復は `tests/p2362/run.py` のみ。算術の直接呼出し・入れ子呼出しは、位置付き本文と範囲注記2行をstderr完全一致で検査する。引数の誤りは従来の1行を完全一致で検査する。各拒否例には4入口があり、新規結果なし、既存結果の内容と inode・mtime の保全も検査する。ガード付き例はstrict C17とnative O0・O2を実行する。 [修復PR](https://github.com/wakairo/NewLang_Compiler/pull/2636)

試験には修復headから構築したGCC 14 Releaseフロントエンドを使用した。重点4件と `p2362` の詳細実行結果を添付した。LLVMを含む自然CIは [Compiler validation](https://github.com/wakairo/NewLang_Compiler/actions/runs/52513873569) と [Production](https://github.com/wakairo/NewLang_Compiler/actions/runs/52513873697) を参照する。
