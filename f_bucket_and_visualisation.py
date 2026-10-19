# This file is implemented to show how the parser's error rate changes with distance with buckets.

import math
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import b_configuration as config


# LD: 1 | 2 | 3 | 4 | 5-6 | 7-9 | 10+
LD_EDGES = [1, 2, 3, 4, 5, 7, 10, float("inf")]
LD_LABELS = ["1", "2", "3", "4", "5-6", "7-9", "10+"]

# RD: 2 | 3 | 4 | 5 | 6 | 7+
RD_EDGES = [2, 3, 4, 5, 6, 7, float("inf")]
RD_LABELS = ["2", "3", "4", "5", "6", "7+"]


# We handle with only ONE type of distance at a time,
# arcs will be grouped based on the distance handled into buckets,
# and errors will also be count correspondingly
def bucket_table(table, column, edges, labels):
    # We use left-closed and right-open interval for pd.cut
    buckets = pd.cut(table[column], bins=edges, labels=labels, right=False)

    # We are grouping arcs here
    grouped = table.groupby(buckets)["UAS"]

    result = pd.DataFrame({
        # Number of arcs
        "arcs": grouped.size(),
        # Error = number of arcs - correct as UAS = 1 if correct
        "errors": grouped.size() - grouped.sum(),
    })

    result["error_rate"] = result["errors"] / result["arcs"]
    result.index.name = "bucket"
    return result.reset_index()

# We are doing the visualisation by drawing a line chart here
SURFACE = "#ffffff"
INK = "#000000"
INK_SOFT = "#444444"
GRID = "#dddddd"
LINE = "#000000"
def draw_panel(ax, table, title):
    x = list(range(len(table)))
    y = [rate * 100 for rate in table["error_rate"]]

    ax.plot(x, y, color=LINE, linewidth=2, marker="o", markersize=8,
            markerfacecolor=LINE, markeredgecolor=SURFACE, markeredgewidth=2)

    ax.annotate(f"{y[-1]:.1f}%", (x[-1], y[-1]), textcoords="offset points",
                xytext=(0, 12), ha="center", fontsize=9, color=INK)

    # horizontal axis: the bucket name, and under it how many arcs the bucket holds.
    ax.set_xticks(x)
    ax.set_xticklabels([f"{b}\n(n={n:,})" for b, n in zip(table["bucket"], table["arcs"])],
                       fontsize=8.5, color=INK_SOFT)
    ax.set_title(title, fontsize=11, color=INK, loc="left", pad=10)

    ax.set_facecolor(SURFACE)
    ax.yaxis.grid(True, color=GRID, linewidth=1)
    ax.set_axisbelow(True)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(GRID)
    ax.tick_params(axis="y", labelsize=9, labelcolor=INK_SOFT, length=0)
    ax.tick_params(axis="x", length=0)

def plot_buckets(table, title, y_max, out_file):
    fig, ax = plt.subplots(figsize=(6, 4.2))
    fig.patch.set_facecolor(SURFACE)
    draw_panel(ax, table, title)
    ax.set_ylabel("Head error rate (%)", fontsize=10, color=INK_SOFT)
    ax.set_ylim(0, y_max)

    fig.text(0.01, -0.03,
             "n = number of arcs in the bucket. Punctuation and root words are excluded.",
             fontsize=8.5, color=INK_SOFT)
    fig.tight_layout()
    fig.savefig(out_file, dpi=200, bbox_inches="tight", facecolor=SURFACE)
    plt.close(fig)

def main():
    table = pd.read_csv(config.arcs_path())

    ld = bucket_table(table, "linear_distance", LD_EDGES, LD_LABELS)
    rd = bucket_table(table, "root_distance", RD_EDGES, RD_LABELS)

    # Outputs
    both = pd.concat([ld.assign(variable="LD"), rd.assign(variable="RD")], ignore_index=True)
    both = both[["variable", "bucket", "arcs", "errors", "error_rate"]]
    csv_file = config.OUT_DIR / f"buckets_{config.SPLIT}.csv"
    csv_file.parent.mkdir(parents=True, exist_ok=True)
    both.to_csv(csv_file, index=False)

    print(f"{len(table)} arcs, overall error rate = {1 - table['UAS'].mean():.4f}")
    print("\nBy linear distance (LD):")
    print(ld.to_string(index=False, formatters={"error_rate": "{:.4f}".format}))
    print("\nBy distance to root (RD):")
    print(rd.to_string(index=False, formatters={"error_rate": "{:.4f}".format}))
    print(f"\nwrote {csv_file}")
    y_max = max(ld["error_rate"].max(), rd["error_rate"].max()) * 100 * 1.15
    ld_file = config.OUT_DIR / f"buckets_LD_{config.SPLIT}.png"
    rd_file = config.OUT_DIR / f"buckets_RD_{config.SPLIT}.png"
    plot_buckets(ld, "Linear Distance (LD)", y_max, ld_file)
    plot_buckets(rd, "Root Distance (RD)", y_max, rd_file)
    print(f"wrote {ld_file}")
    print(f"wrote {rd_file}")



if __name__ == "__main__":
    main()