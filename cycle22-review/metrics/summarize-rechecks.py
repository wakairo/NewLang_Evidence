"""Summarize paired compiler measurements for the public threshold cases."""
from pathlib import Path
import json
import sys

path=Path(sys.argv[1])
rows=json.loads(path.read_text())
result={}
for key,row in rows.items():
    base=row["median"]["base"]
    candidate=row["median"]["candidate"]
    measurements=row["samples"]
    outcome_changes=0
    for sample in measurements:
        first=[sample[v] for v in ("base","candidate")]
        outcome_changes+=any(first[0][k]!=first[1][k] for k in
                             ("outcome","rc","first_diagnostic","first_error"))
    max_rss={v:max(sample[v]["peak_rss_kib"] for sample in measurements)
             for v in ("base","candidate")}
    exceeds_rss=max_rss["candidate"]>max(1.2*max_rss["base"],256*1024)
    result[key]={
        "group":row["group"],"case":row["case"],"mode":row["mode"],
        "selection":row["reason"],"median":row["median"],
        "cpu_ratio":round(candidate["cpu_s"]/base["cpu_s"],4),
        "wall_ratio":round(candidate["wall_s"]/base["wall_s"],4),
        "max_rss_kib":max_rss,
        "cpu_above_threshold":candidate["cpu_s"]>=.5 and candidate["cpu_s"]>1.2*base["cpu_s"],
        "rss_above_threshold":exceeds_rss,
        "outcome_or_diagnostic_differences":outcome_changes,
    }
path.with_name("summary.json").write_text(json.dumps(result,indent=2)+"\n")
print("rechecked",len(result))
for key,row in result.items():
    print(key,row["group"],row["case"],row["cpu_ratio"],row["wall_ratio"],
          row["cpu_above_threshold"],row["rss_above_threshold"],row["outcome_or_diagnostic_differences"])
