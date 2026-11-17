# This file is to visualise the regressions

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import b_configuration as config
from g_regressions import prepare, fit_model, add_type_models, MODELS

table = pd.read_csv(config.arcs_path())
data = prepare(table)
add_type_models(data)
fits = {name: fit_model(data, predictors) for name, predictors in MODELS.items()}

# Predicted head error probability when ONE variable changes and all others stay at their sample means
def probability_curve(fit, predictors, column, values):
    others = [p for p in predictors if p != column]
    base = fit.params["const"] + sum(fit.params[p] * data[p].mean() for p in others)
    z = base + fit.params[column] * np.log(values)
    return 1 / (1 + np.exp(-z))


VARIABLES = {
    "log_SL": ("sentence_length", "Sentence length (words)"),
    "log_LD": ("linear_distance", "Linear distance (words)"),
    "log_RD": ("root_distance", "Distance to root (arcs)"),
}

# Draw one figure for a pair of models, e.g. M1 and M1T: one panel per variable, two lines per panel.
def draw_pair(name):
    shown = MODELS[name]                                          # the variables of the model without type
    fig, axes = plt.subplots(1, len(shown), figsize=(4 * len(shown), 4), sharey=True, squeeze=False)
    for ax, column in zip(axes[0], shown):
        raw, label = VARIABLES[column]
        # Only draw where there is data: from the minimum to the 99th percentile
        values = np.arange(int(table[raw].min()), int(table[raw].quantile(0.99)) + 1)
        for model, style, text in [(name, "-", "without type"), (name + "T", "--", "with type")]:
            probability = probability_curve(fits[model], MODELS[model], column, values)
            ax.plot(values, probability * 100, color="black", linestyle=style, label=text)
        ax.set_xlabel(label)
    axes[0][0].set_ylabel("Predicted head error rate (%)")
    axes[0][0].legend()
    fig.suptitle(name + " vs " + name + "T: " + " + ".join(p.replace("log_", "") for p in shown))
    fig.tight_layout()
    config.OUT_DIR.mkdir(parents=True, exist_ok=True)
    fig.savefig(config.OUT_DIR / f"regression_curve_{name}_{config.SPLIT}.png", dpi=200)
    plt.close(fig)

for name in ["M0", "M1", "M2", "M3"]:
    draw_pair(name)