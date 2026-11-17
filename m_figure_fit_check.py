# This file is to check how well M3 fits the data:
# the observed head error rate in every bucket against the average error rate that M3 predicts for the arcs in that bucket

import pandas as pd
import matplotlib.pyplot as plt
import b_configuration as config
from f_bucket_and_visualisation import bucket_table, LD_EDGES, LD_LABELS, RD_EDGES, RD_LABELS
from g_regressions import prepare, fit_model, MODELS

table = pd.read_csv(config.arcs_path())
data = prepare(table)
fit = fit_model(data, MODELS["M3"])

# Predicted probability of a head error for every arc
table["predicted"] = fit.predict()

PANELS = [
    ("LD", "linear_distance", LD_EDGES, LD_LABELS, "Linear distance (words)"),
    ("RD", "root_distance", RD_EDGES, RD_LABELS, "Distance to root (arcs)"),
]

fig, axes = plt.subplots(1, 2, figsize=(10, 4), sharey=True)
results = []
for ax, (name, column, edges, labels, xlabel) in zip(axes, PANELS):
    result = bucket_table(table, column, edges, labels)

    # The same buckets as in bucket_table, with the average predicted probability inside each
    buckets = pd.cut(table[column], bins=edges, labels=labels, right=False)
    predicted = table.groupby(buckets, observed=False)["predicted"].mean()
    result["predicted"] = result["bucket"].map(predicted).astype(float)

    x = [f"{b}\n(n={n:,})" for b, n in zip(result["bucket"], result["arcs"])]
    ax.plot(x, result["error_rate"] * 100, color="black", marker="o", label="Observed")
    ax.plot(x, result["predicted"] * 100, color="black", linestyle="--", marker="o",
            markerfacecolor="white", label="M3 predicted")
    ax.set_xlabel(xlabel)
    results.append(result.assign(variable=name))

axes[0].set_ylabel("Head error rate (%)")
axes[0].legend()
fig.tight_layout()

out_file = config.OUT_DIR / f"figure_fit_check_M3_{config.SPLIT}.png"
fig.savefig(out_file, dpi=200)
plt.close(fig)

# The numbers behind the figure
numbers = pd.concat(results)[["variable", "bucket", "arcs", "errors", "error_rate", "predicted"]]
numbers["difference"] = numbers["predicted"] - numbers["error_rate"]
csv_file = config.OUT_DIR / f"figure_fit_check_M3_{config.SPLIT}.csv"
numbers.to_csv(csv_file, index=False)

print(numbers.to_string(index=False, float_format=lambda v: f"{v:.4f}"))
print(f"wrote {out_file}")
print(f"wrote {csv_file}")
