# This file is to show that the two distances mask each other:
# the effect of RD when it is the only distance in the model (M2) and when LD is also in the model (M3),
# for all arcs and for each relation type

import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.ticker import ScalarFormatter, NullFormatter
import b_configuration as config

overall = pd.read_csv(config.OUT_DIR / f"regression_coefficients_{config.SPLIT}.csv")
by_type = pd.read_csv(config.OUT_DIR / f"regression_by_type_coefficients_{config.SPLIT}.csv")

# Doubling effect of RD: one value per model for all arcs, one column per model for the types
overall_rd = overall[overall["term"] == "log_RD"].set_index("model")["doubling"]
type_rd = by_type[by_type["term"] == "log_RD"].pivot(index="type", columns="model", values="doubling")

fig, ax = plt.subplots(figsize=(5, 5))
for deprel, row in type_rd.iterrows():
    ax.plot([0, 1], [row["M2"], row["M3"]], color="0.6", marker="o", markersize=3, linewidth=1)
    ax.text(1.03, row["M3"], deprel, va="center", fontsize=8)
ax.plot([0, 1], [overall_rd["M2"], overall_rd["M3"]], color="black", marker="o", linewidth=2.5)
ax.text(-0.03, overall_rd["M2"], "all arcs", ha="right", va="center", fontsize=9, fontweight="bold")

# 1 means no effect: the odds do not change when RD doubles
ax.axhline(1, color="black", linestyle=":", linewidth=1)
ax.set_yscale("log")
ax.set_ylim(0.75, 4.6)
ax.set_yticks([0.8, 1, 1.5, 2, 3, 4])
ax.yaxis.set_major_formatter(ScalarFormatter())
ax.yaxis.set_minor_formatter(NullFormatter())
ax.set_xticks([0, 1])
ax.set_xticklabels(["RD alone\n(M2)", "RD with LD\n(M3)"])
ax.set_xlim(-0.4, 1.3)
ax.set_ylabel("Odds multiplier when RD doubles")
fig.tight_layout()

out_file = config.OUT_DIR / f"figure_masking_RD_{config.SPLIT}.png"
fig.savefig(out_file, dpi=200)
plt.close(fig)

print(f"all arcs: M2 = {overall_rd['M2']:.2f}, M3 = {overall_rd['M3']:.2f}")
print(type_rd.round(2).to_string())
print(f"wrote {out_file}")
