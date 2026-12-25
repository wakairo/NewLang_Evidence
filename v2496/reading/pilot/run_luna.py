#!/usr/bin/env python3
"""安いモデル（gpt-6-luna）で、同じ54回を走らせる。計画は ../PLAN_WEAK.md。run_openai.py とは、モデル、単価、置き場所だけが違う。

  python3 run_luna.py check / probe / pilot / score

鍵は、環境変数 PANK_PILOT_OPENAI_KEY から読むだけ。記録は ~/pank-reading-pilot-luna に置く。"""
import argparse, pathlib, sys
import run_openai as o

o.MODEL, o.IN, o.OUT = "gpt-6-luna", 0.125e-6, 0.5e-6  # 2026-12-25の一覧（ドル）。入力は、キャッシュ書込みの高い方で数える
if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("what", choices=["check", "probe", "pilot", "score"])
    a.add_argument("--out", type=pathlib.Path, default=pathlib.Path.home() / "pank-reading-pilot-luna")
    a = a.parse_args()
    if a.what in ("probe", "pilot") and not o.KEY:
        sys.exit("環境変数 PANK_PILOT_OPENAI_KEY に鍵がありません。")
    a.out.mkdir(parents=True, exist_ok=True)
    try:
        {"check": o.check, "probe": o.probe, "pilot": o.pilot, "score": o.score}[a.what](a.out)
    except o.Stop as e:
        sys.exit(f"送れませんでした。{e}")
