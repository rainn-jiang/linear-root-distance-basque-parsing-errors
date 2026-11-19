# This file is to check how well M3 fits the data:
# for every value of LD and of RD, the observed head error rate against the average error rate that M3 predicts for the arcs with this value
# The figures only show values with enough arcs (MIN_NUM_ARCS), because a rate over one or two arcs is only noise; the csv keeps all values

import pandas as pd
import matplotlib.pyplot as plt
import b_configuration as config
from g_regressions import prepare, fit_model, MODELS, MIN_NUM_ARCS

table = pd.read_csv(config.arcs_path())
data = prepare(table)
fit = fit_model(data, MODELS["M3"])

# Observed error (1 = head error) and the probability of a head error that M3 predicts for every arc
table["error"] = 1 - table["UAS"]
table["predicted"] = fit.predict()

VARIABLES = [
    ("LD", "linear_distance", "Linear distance (words)"),
    ("RD", "root_distance", "Distance to root (arcs)"),
]

results = []
for name, column, xlabel in VARIABLES:
    # One row per value of the variable: no buckets
    result = table.groupby(column).agg(
        arcs=("error", "size"),
        errors=("error", "sum"),
        error_rate=("error", "mean"),
        predicted=("predicted", "mean"),
    ).reset_index().rename(columns={column: "distance"})

    # One figure per variable
    shown = result[result["arcs"] >= MIN_NUM_ARCS]
    fig, ax = plt.subplots(figsize=(5, 4))
    ax.plot(shown["distance"], shown["error_rate"] * 100, color="black", marker="o", label="Observed")
    ax.plot(shown["distance"], shown["predicted"] * 100, color="black", linestyle="--", marker="o",
            markerfacecolor="white", label="M3 predicted")
    ax.set_xlabel(xlabel)
    ax.set_ylabel("Head error rate (%)")
    ax.legend()
    fig.tight_layout()

    out_file = config.OUT_DIR / f"figure_fit_check_M3_{name}_{config.SPLIT}.png"
    fig.savefig(out_file, dpi=200)
    plt.close(fig)
    print(f"wrote {out_file}")

    results.append(result.assign(variable=name))

# The numbers behind the figures
numbers = pd.concat(results)[["variable", "distance", "arcs", "errors", "error_rate", "predicted"]]
numbers["difference"] = numbers["predicted"] - numbers["error_rate"]
csv_file = config.OUT_DIR / f"figure_fit_check_M3_{config.SPLIT}.csv"
numbers.to_csv(csv_file, index=False)

print(numbers.to_string(index=False, float_format=lambda v: f"{v:.4f}"))
print(f"wrote {csv_file}")
