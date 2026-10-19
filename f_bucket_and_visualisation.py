# This file is implemented to show how the parser's error rate changes with distance with buckets.

import math
import pandas as pd
import matplotlib
import matplotlib.pyplot as plt
import b_configuration as config

LD_EDGES = [1, 2, 3, 4, 5, 7, 10, float("inf")]
LD_LABELS = ["1", "2", "3", "4", "5-6", "7-9", "10+"]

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
def plot_buckets(table, title, y_max, out_file):
    x = [f"{b}\n(n={n:,})" for b, n in zip(table["bucket"], table["arcs"])]
    plt.plot(x, table["error_rate"] * 100, marker="o", color="black")
    plt.ylim(0, y_max)
    plt.title(title)
    plt.ylabel("Head error rate (%)")
    plt.savefig(out_file, bbox_inches="tight", dpi=150)
    plt.clf()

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