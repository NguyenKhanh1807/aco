
import csv, sys
import matplotlib.pyplot as plt

def load(path):
    with open(path, "r") as f:
        r = list(csv.DictReader(f))
    # cast
    for row in r:
        for k in ["coverage","len","turns","overlap","time_sec"]:
            row[k] = float(row[k])
    return r

def main(path_csv):
    rows = load(path_csv)
    # example: average by method
    from collections import defaultdict
    agg = defaultdict(lambda: {"coverage":0,"len":0,"turns":0,"overlap":0,"time_sec":0,"n":0})
    for row in rows:
        a = agg[row["method"]]
        for k in ["coverage","len","turns","overlap","time_sec"]:
            a[k] += row[k]
        a["n"] += 1
    for m in agg:
        a = agg[m]
        for k in ["coverage","len","turns","overlap","time_sec"]:
            a[k] /= max(1,a["n"])

    # simple bar chart: avg length by method
    methods = list(agg.keys())
    lens = [agg[m]["len"] for m in methods]

    plt.figure()
    plt.bar(methods, lens)
    plt.title("Average Path Length by Method")
    plt.ylabel("Length")
    plt.tight_layout()
    plt.show()

if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else "results_template.csv"
    main(path)
