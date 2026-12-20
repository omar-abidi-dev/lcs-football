import statistics
import time

import matplotlib
matplotlib.use("Agg")  # save the graphs as image files
import matplotlib.pyplot as plt
import pandas as pd

from lcs import lcs_iterative, lcs_memo, lcs_recursive

REPEATS = 5  # run everything 5 times and keep the median
SMALL_SIZES = [1, 2, 4, 6, 8, 10, 12, 14, 16]
WORST_SIZES = [1, 2, 4, 6, 8, 10, 11, 12]
LARGE_SIZES = [1, 10, 50, 100, 250, 500, 1000, 1500, 2000, 3000]


def measure(lcs, a, b):
    """Return the median running time in milliseconds."""
    times = []
    for _ in range(REPEATS):
        start = time.perf_counter()
        lcs(a, b)
        times.append((time.perf_counter() - start) * 1000)
    return statistics.median(times)


# One team's season is too short for big inputs, so use all the events
# of the two leagues with the most events.
df = pd.read_csv("data/clean_events.csv")
league1, league2 = df["league"].value_counts().index[:2]
text1 = "".join(df.loc[df["league"] == league1, "symbol"])
text2 = "".join(df.loc[df["league"] == league2, "symbol"])
print(f"Leagues {league1} ({len(text1)} events) and {league2} ({len(text2)} events)")

results = []


def run(name, lcs, n, a, b):
    ms = measure(lcs, a, b)
    results.append({"version": name, "n": n, "time_ms": ms})
    print(f"{name:<28} n = {n:<5} {ms:12.4f} ms")


for n in sorted(set(SMALL_SIZES + LARGE_SIZES)):
    a, b = text1[:n], text2[:n]
    run("Iterative", lcs_iterative, n, a, b)
    run("Recursive + memo", lcs_memo, n, a, b)
    if n in SMALL_SIZES:
        run("Plain recursive", lcs_recursive, n, a, b)

# Worst case for plain recursion: no letters ever match
for n in WORST_SIZES:
    run("Plain recursive, worst case", lcs_recursive, n, "G" * n, "Y" * n)

table = pd.DataFrame(results)
table.to_csv("data/benchmark.csv", index=False)

COLORS = {"Iterative": "#257de0", "Recursive + memo": "#f47230",
          "Plain recursive": "#00b894", "Plain recursive, worst case": "#f2a600"}
MARKERS = {"Iterative": "o", "Recursive + memo": "s",
           "Plain recursive": "^", "Plain recursive, worst case": "D"}


def draw(names, max_n, title, filename, log_scale):
    fig, ax = plt.subplots(figsize=(8, 5))
    for name in names:
        rows = table[(table["version"] == name) & (table["n"] <= max_n)]
        ax.plot(rows["n"], rows["time_ms"], label=name, color=COLORS[name],
                marker=MARKERS[name], markersize=7, linewidth=2)
    if log_scale:
        ax.set_yscale("log")
    ax.set_title(title, loc="left")
    ax.set_xlabel("Input size n (letters in each sequence)")
    ax.set_ylabel("Running time (ms, log scale)" if log_scale else "Running time (ms)")
    ax.grid(axis="y", color="#e4e4e0", linewidth=0.8)
    ax.set_axisbelow(True)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(filename, dpi=200)
    plt.close(fig)


draw(list(COLORS), 16, "Small inputs: plain recursion grows exponentially",
     "graph_small.png", log_scale=True)
draw(["Iterative", "Recursive + memo"], 3000,
     "Large inputs: both fast versions grow as n²",
     "graph_large.png", log_scale=False)
print("Saved data/benchmark.csv, graph_small.png and graph_large.png")
