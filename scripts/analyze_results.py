# analyze_results.py
import os
import argparse
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt


def load_results(csv_path: str) -> pd.DataFrame:
    if not os.path.exists(csv_path):
        raise FileNotFoundError(f"results csv not found: {csv_path}")

    df = pd.read_csv(csv_path)

    # Chuẩn hoá tên cột (phòng khi csv khác header)
    rename = {
        "map": "map",
        "method": "method",
        "coverage": "coverage",
        "len": "length",
        "turns": "turns",
        "overlap": "overlap",
        "time_sec": "time_sec",
    }
    df = df.rename(columns=rename)

    # Ép kiểu số cho các metric
    for c in ["coverage", "length", "turns", "overlap", "time_sec"]:
        if c in df.columns:
            df[c] = pd.to_numeric(df[c], errors="coerce")

    # Loại bỏ dòng thiếu dữ liệu quan trọng
    required = ["map", "method", "coverage", "length", "turns", "overlap", "time_sec"]
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError(f"missing required columns in csv: {missing}")

    df = df.dropna(subset=required)
    return df


def summarize_overall(df: pd.DataFrame) -> pd.DataFrame:
    # Trung bình theo phương pháp
    overall = (
        df.groupby("method", as_index=False)[
            ["coverage", "length", "turns", "overlap", "time_sec"]
        ]
        .mean()
        .sort_values("method")
        .reset_index(drop=True)
    )
    return overall


def summarize_by_map(df: pd.DataFrame) -> pd.DataFrame:
    # So sánh lawnmower vs aco cho từng map
    metrics = ["coverage", "length", "turns", "overlap", "time_sec"]
    rows = []
    for m in sorted(df["map"].unique()):
        sub = df[df["map"] == m]
        if {"lawnmower", "aco"}.issubset(set(sub["method"])):
            lm = sub[sub["method"] == "lawnmower"][metrics].mean()
            ac = sub[sub["method"] == "aco"][metrics].mean()
            rows.append(
                {
                    "map": m,
                    "lm_coverage": lm["coverage"],
                    "aco_coverage": ac["coverage"],
                    "lm_length": lm["length"],
                    "aco_length": ac["length"],
                    "lm_turns": lm["turns"],
                    "aco_turns": ac["turns"],
                    "lm_overlap": lm["overlap"],
                    "aco_overlap": ac["overlap"],
                    "lm_time": lm["time_sec"],
                    "aco_time": ac["time_sec"],
                    "Δcoverage(aco-lm)": ac["coverage"] - lm["coverage"],
                    "Δlength(aco-lm)": ac["length"] - lm["length"],
                    "Δturns(aco-lm)": ac["turns"] - lm["turns"],
                    "Δoverlap(aco-lm)": ac["overlap"] - lm["overlap"],
                    "Δtime(aco-lm)": ac["time_sec"] - lm["time_sec"],
                }
            )
    return pd.DataFrame(rows)


def save_table(df: pd.DataFrame, out_csv: str) -> None:
    os.makedirs(os.path.dirname(out_csv), exist_ok=True)
    df.to_csv(out_csv, index=False, encoding="utf-8")
    print("Saved table:", out_csv)


def bar_plot_avg(df_overall: pd.DataFrame, outdir: str) -> None:
    os.makedirs(outdir, exist_ok=True)

    def bar_one(metric, ylabel=None, title=None, filename=None):
        plt.figure(figsize=(6, 4))
        x = df_overall["method"]
        y = df_overall[metric]
        plt.bar(x, y)
        plt.title(title or metric)
        plt.ylabel(ylabel or metric)
        plt.tight_layout()
        out = os.path.join(outdir, filename or f"avg_{metric}.png")
        plt.savefig(out, dpi=220)
        plt.close()
        print("Saved figure:", out)

    bar_one("coverage", ylabel="%", title="Average Coverage by Method", filename="avg_coverage.png")
    bar_one("length", ylabel="Length", title="Average Path Length by Method", filename="avg_length.png")
    bar_one("turns", ylabel="Turns", title="Average Turns by Method", filename="avg_turns.png")
    bar_one("overlap", ylabel="Ratio", title="Average Overlap by Method", filename="avg_overlap.png")
    bar_one("time_sec", ylabel="Seconds", title="Average Runtime by Method", filename="avg_time.png")


def bar_plot_per_map(df_map: pd.DataFrame, outdir: str) -> None:
    os.makedirs(outdir, exist_ok=True)
    # Vẽ coverage/length/turns/overlap/time cho từng map (lawnmower vs aco)
    for metric in ["coverage", "length", "turns", "overlap", "time"]:
        col_lm = f"lm_{metric}"
        col_aco = f"aco_{metric}" if metric != "time" else "aco_time"
        if col_lm not in df_map.columns or col_aco not in df_map.columns:
            continue

        plt.figure(figsize=(max(6, 0.22 * len(df_map)), 4.2))
        idx = np.arange(len(df_map))
        width = 0.4
        plt.bar(idx - width / 2, df_map[col_lm], width, label="lawnmower")
        plt.bar(idx + width / 2, df_map[col_aco], width, label="aco")
        plt.xticks(idx, df_map["map"], rotation=45, ha="right")
        ylabel = "Seconds" if metric == "time" else ("%" if metric == "coverage" else metric.capitalize())
        plt.ylabel(ylabel)
        plt.title(f"{metric.capitalize()} per Map")
        plt.legend()
        plt.tight_layout()
        out = os.path.join(outdir, f"{metric}_per_map.png")
        plt.savefig(out, dpi=220)
        plt.close()
        print("Saved figure:", out)


def quick_findings(df_map: pd.DataFrame) -> str:
    lines = []
    if df_map.empty:
        return "No per-map comparison available."

    # Maps ACO thắng theo coverage / length
    win_cov = df_map[df_map["Δcoverage(aco-lm)"] > 0]
    win_len = df_map[df_map["Δlength(aco-lm)"] < 0]
    lines.append(f"- Maps ACO coverage > lawnmower: {len(win_cov)}/{len(df_map)}")
    if not win_cov.empty:
        lines.append("  " + ", ".join(win_cov["map"].tolist()))
    lines.append(f"- Maps ACO length < lawnmower: {len(win_len)}/{len(df_map)}")
    if not win_len.empty:
        lines.append("  " + ", ".join(win_len["map"].tolist()))

    # Top chênh lệch
    worst_len = df_map.sort_values("Δlength(aco-lm)", ascending=False).head(3)[["map", "Δlength(aco-lm)"]]
    best_cov = df_map.sort_values("Δcoverage(aco-lm)", ascending=False).head(3)[["map", "Δcoverage(aco-lm)"]]
    lines.append("- Top 3 ACO ↑coverage vs lm:\n" + best_cov.to_string(index=False))
    lines.append("- Top 3 ACO ↑length (tệ nhất):\n" + worst_len.to_string(index=False))
    return "\n".join(lines)


def main(csv_path: str, outdir: str) -> None:
    csv_path = os.path.abspath(csv_path)
    outdir = os.path.abspath(outdir)
    os.makedirs(outdir, exist_ok=True)

    df = load_results(csv_path)
    print(f"Loaded {len(df)} rows from {csv_path}")

    overall = summarize_overall(df)
    if not overall.empty:
        save_table(overall, os.path.join(outdir, "overall_summary.csv"))
        bar_plot_avg(overall, outdir)
    else:
        print("WARNING: overall summary is empty.")

    by_map = summarize_by_map(df)
    if not by_map.empty:
        save_table(by_map, os.path.join(outdir, "per_map_comparison.csv"))
        bar_plot_per_map(by_map, outdir)
        print("\n=== QUICK FINDINGS ===")
        print(quick_findings(by_map))
    else:
        print("WARNING: per-map comparison needs both lawnmower and aco for each map.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--csv", default="results/results.csv", help="path to results.csv")
    parser.add_argument("--outdir", default="results/report", help="output dir for tables & figures")
    args = parser.parse_args()
    main(args.csv, args.outdir)
