"""Runs the one-hour comparison (fixed timer vs smart signal) and saves results.

Usage:  python compare.py
Output: results.csv and comparison.png in the same folder.
"""
import matplotlib.pyplot as plt
import pandas as pd

from traffic_signal import BALANCED, UNBALANCED, run_hour

PATTERNS = {"Unbalanced": UNBALANCED, "Balanced": BALANCED}


def main():
    rows, series = [], {}
    for name, rates in PATTERNS.items():
        for mode in ("fixed", "smart"):
            r = run_hour(mode, rates)
            series[(name, mode)] = r["series"]
            rows.append({"Traffic": name, "Signal": mode, "Average wait (s)": r["avg_wait"],
                         "Longest queue": r["max_queue"], "Vehicles passed": r["passed"],
                         "Still waiting": r["still_waiting"]})
    df = pd.DataFrame(rows)
    print(df.to_string(index=False))
    df.to_csv("results.csv", index=False)

    fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 4))
    pivot = df.pivot(index="Traffic", columns="Signal", values="Average wait (s)")
    pivot[["fixed", "smart"]].plot.bar(ax=a1, color=["#C8102E", "#002060"], rot=0)
    a1.set_title("Average waiting time (1 hour)")
    a1.set_ylabel("seconds")
    minutes = [5 * (i + 1) for i in range(len(series[("Unbalanced", "fixed")]))]
    a2.plot(minutes, series[("Unbalanced", "fixed")], color="#C8102E", marker="o", label="fixed")
    a2.plot(minutes, series[("Unbalanced", "smart")], color="#002060", marker="o", label="smart")
    a2.set_title("Average wait over time (unbalanced traffic)")
    a2.set_xlabel("minutes")
    a2.set_ylabel("seconds")
    a2.legend()
    fig.tight_layout()
    fig.savefig("comparison.png", dpi=150)
    print("Saved results.csv and comparison.png")


if __name__ == "__main__":
    main()
