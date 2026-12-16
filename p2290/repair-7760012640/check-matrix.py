from pathlib import Path

root = Path(__file__).resolve().parent
count = reopened = successful = distinct_refusals = 0
print("case\tparse-entry\tcheck-entry\tbase\tprior\tfinal\tbase-diagnostic\tfinal-diagnostic")
for suffix in ("matrix", "adjacent"):
    columns = []
    for pin in ("base", "prior", "final"):
        data = (root / f"{pin}-{suffix}.tsv").read_text().splitlines()[1:]
        columns.append([line.split("\t") for line in data])
    assert len(columns[0]) == len(columns[1]) == len(columns[2])
    for base, prior, final in zip(*columns):
        assert base[:4] == prior[:4] == final[:4], (base, prior, final)
        assert (base[4] == "0") == (final[4] == "0"), (base, final)
        count += 1
        if final[4] == "0":
            successful += 1
            reopened += prior[4] != "0"
        elif base[4:] != final[4:]:
            distinct_refusals += 1
        print(*base[:3], base[4], prior[4], final[4], base[5], final[5], sep="\t")
print(f"{count} identical acceptance rows, {successful} accepted, "
      f"{reopened} restored, {distinct_refusals} distinct rejection statuses")
