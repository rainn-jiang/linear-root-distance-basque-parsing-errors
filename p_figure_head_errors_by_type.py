# This file is to draw the head errors by dependency type for the paper:
# the share of all head errors that falls on each type (bar) against the share of all arcs that the type makes up (diamond).
# i_mistake_per_type.py draws the same for head, label and overall errors; here only head errors are shown.

import pandas as pd
import matplotlib.pyplot as plt
import b_configuration as config

result = pd.read_csv(config.OUT_DIR / f"error_by_type_{config.SPLIT}.csv", index_col="deprel")

# Smallest first, so that the type with the most head errors ends up on top
data = result.sort_values("share_of_head_errors")

fig, ax = plt.subplots(figsize=(5, 7))
ax.barh(data.index, data["share_of_head_errors"] * 100, color="black")
# White diamond = how much of ALL arcs this type makes up
ax.plot(data["share_of_arcs"] * 100, data.index, linestyle="", marker="D", markersize=6,
        markerfacecolor="white", markeredgecolor="black", zorder=3, label="Share of all arcs")
ax.set_xlabel("Share of all head errors (%)")
ax.xaxis.grid(True, color="#dddddd")
ax.set_axisbelow(True)
ax.legend(loc="lower right")
fig.tight_layout()

out_file = config.OUT_DIR / f"figure_head_errors_by_type_{config.SPLIT}.png"
fig.savefig(out_file, dpi=200)
plt.close(fig)
print(f"wrote {out_file}")
