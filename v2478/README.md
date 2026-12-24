# V #2478

musl由来のリスト操作に同じ仕様変更を加え、CとPankを比べた記録。[NewLang_Compiler #2478](https://github.com/wakairo/NewLang_Compiler/issues/2478)

- [RESULTS.md](RESULTS.md)：結果
- [CONTRACT.md](CONTRACT.md)：測る前に固定した契約、変更、誤り、予測、数え方

再現（`N` は newlangc、`TRACE` は NewLang_Compiler の `tests/p2429/trace.c`）：

```
python3 -I tools/make_base.py <Compiler>/tests/p2463/t2_fn.nl pank/base
python3 -I tools/make_changes.py . ; python3 -I tools/make_probes.py .
tools/pank.sh $N pank/*/*.nl ; tools/c_positive.sh
python3 -I tools/make_faults.py . /tmp/f
(cd /tmp/f/pank && <ここ>/tools/pank.sh $N *.nl) ; python3 -I tools/measure_c.py . /tmp/f faults-c.tsv
python3 -I tools/count.py .
```

`faults-c-lto.txt` は、分割版の各誤りを `gcc-14 -O0 -flto -fanalyzer` で別々にコンパイルし、リンク時に出た警告。最初の空行は初期実装（警告なし）。
`insque`／`remque` の本文は musl（MIT）の `src/search/insque.c` に由来する。

## 統合版での測り直し（2026-12-24）

入口は `recheck/RESULTS.md`、決め方は `recheck/RULES.md`、人の作業時間の実験案は `recheck/EXPERIMENT.md`。

作業時間の実験の準備一式は `experiment/README.md`（実施は未定）。
