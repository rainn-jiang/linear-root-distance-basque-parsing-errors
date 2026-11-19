# This file is to show that the two distances suppress each other:
# the effect of each distance when it is the only distance in the model (M1 for LD, M2 for RD)
# and when the other distance is also in the model (M3), for all arcs and for each relation type

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.ticker import ScalarFormatter, NullFormatter
import b_configuration as config

overall = pd.read_csv(config.OUT_DIR / f"regression_coefficients_{config.SPLIT}.csv")
by_type = pd.read_csv(config.OUT_DIR / f"regression_by_type_coefficients_{config.SPLIT}.csv")

# One panel per distance: (term, name, model with this distance alone, name of the other distance)
PANELS = [("log_RD", "RD", "M2", "LD"), ("log_LD", "LD", "M1", "RD")]

# Push labels apart on the log scale so that they do not overlap
def spread(values, gap=0.024):
    order = np.argsort(values)
    position = np.log10(np.array(values)[order])
    for i in range(1, len(position)):
        position[i] = max(position[i], position[i - 1] + gap)
    result = np.empty(len(values))
    result[order] = 10 ** position
    return result

fig, axes = plt.subplots(1, 2, figsize=(8, 5), sharey=True)
for ax, (term, name, alone, other) in zip(axes, PANELS):
    # Doubling effect: one value per model for all arcs, one column per model for the types
    all_arcs = overall[overall["term"] == term].set_index("model")["doubling"]
    types = by_type[by_type["term"] == term].pivot(index="type", columns="model", values="doubling")

    label_y = spread(types["M3"].tolist())
    for (deprel, row), y in zip(types.iterrows(), label_y):
        ax.plot([0, 1], [row[alone], row["M3"]], color="0.6", marker="o", markersize=3, linewidth=1)
        ax.text(1.03, y, deprel, va="center", fontsize=8)
    ax.plot([0, 1], [all_arcs[alone], all_arcs["M3"]], color="black", marker="o", linewidth=2.5)
    ax.text(-0.03, all_arcs[alone], "all arcs", ha="right", va="center", fontsize=9, fontweight="bold")

    # 1 means no effect: the odds do not change when the distance doubles
    ax.axhline(1, color="black", linestyle=":", linewidth=1)
    ax.set_xticks([0, 1])
    ax.set_xticklabels([f"{name} alone\n({alone})", f"{name} with {other}\n(M3)"])
    ax.set_xlim(-0.4, 1.3)
    ax.set_title(name)

    print(f"{name}, all arcs: {alone} = {all_arcs[alone]:.2f}, M3 = {all_arcs['M3']:.2f}")
    print(types[[alone, "M3"]].round(2).to_string())

# The y axis is shared, so both panels use the same scale
axes[0].set_yscale("log")
axes[0].set_ylim(0.75, 4.6)
axes[0].set_yticks([0.8, 1, 1.5, 2, 3, 4])
axes[0].yaxis.set_major_formatter(ScalarFormatter())
axes[0].yaxis.set_minor_formatter(NullFormatter())
axes[0].set_ylabel("Odds multiplier when the distance doubles")
fig.tight_layout()

out_file = config.OUT_DIR / f"figure_suppression_{config.SPLIT}.png"
fig.savefig(out_file, dpi=200)
plt.close(fig)
print(f"wrote {out_file}")
