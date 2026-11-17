# This file is to look at regressions by dependency type
# We are doing the same thing in g and j

from g_regressions import prepare, fit_model, doubling, MODELS
import b_configuration as config
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np

MIN_ERRORS = 100

table = pd.read_csv(config.arcs_path())
data = prepare(table)

types = []
errors = (1 - table["UAS"]).groupby(table["deprel"]).sum()

for deprel, error in errors.items():
    if error > MIN_ERRORS:
        types.append(deprel)
print(errors.sort_values(ascending=False))
print(types)

# Write a fitted model as an expression
def equation(fit):
    text = f"{fit.params['const']:.3f}"
    for term in fit.params.index[1:]:
        coef = fit.params[term]
        sign = "+" if coef >= 0 else "-"
        text += f" {sign} {abs(coef):.3f}*{term.replace('log_', 'log(')})"
    return "Logit P(error) = " + text

# Fit M0-M3 inside every selected type.
fits = {}
for deprel in types:
    subset = data[table["deprel"] == deprel]
    for name, predictors in MODELS.items():
        fits[(deprel, name)] = fit_model(subset, predictors)

models = pd.DataFrame([{
    "type": deprel,
    "model": name,
    "predictors": " + ".join(p.replace("log_", "") for p in MODELS[name]),
    "arcs": int(fit.nobs),
    "head_errors": int(fit.model.endog.sum()),
    "log-likelihood": fit.llf,
    "AIC": -2 * fit.llf + 2 * len(fit.params),
} for (deprel, name), fit in fits.items()])
# Difference between each model and the best model of the SAME type.
models["delta"] = models["AIC"] - models.groupby("type")["AIC"].transform("min")

coefficients = pd.DataFrame([{
    "type": deprel,
    "model": name,
    "term": term,
    "coef": fit.params[term],
    "odds_ratio": np.exp(fit.params[term]),
    "se_clustered": fit.bse[term],
    "p": fit.pvalues[term],
    **doubling(fit, term),
} for (deprel, name), fit in fits.items() for term in fit.params.index if term != "const"])

config.OUT_DIR.mkdir(parents=True, exist_ok=True)
equations = [f"{deprel} {name}: {equation(fit)}" for (deprel, name), fit in fits.items()]
(config.OUT_DIR / f"regression_by_type_equations_{config.SPLIT}.csv").write_text("\n".join(equations) + "\n")
models.to_csv(config.OUT_DIR / f"regression_by_type_models_{config.SPLIT}.csv", index=False)
coefficients.to_csv(config.OUT_DIR / f"regression_by_type_coefficients_{config.SPLIT}.csv", index=False)
print(models.to_string(index=False, float_format=lambda v: f"{v:.4f}"))
print(coefficients.to_string(index=False, float_format=lambda v: f"{v:.4f}"))

# Same as in the other script, but the means now come from the data that is given to the function
def probability_curve(fit, predictors, column, values, data):
    others = [p for p in predictors if p != column]
    base = fit.params["const"] + sum(fit.params[p] * data[p].mean() for p in others)
    z = base + fit.params[column] * np.log(values)
    return 1 / (1 + np.exp(-z))

VARIABLES = {
    "log_SL": ("sentence_length", "Sentence length (words)"),
    "log_LD": ("linear_distance", "Linear distance (words)"),
    "log_RD": ("root_distance", "Distance to root (arcs)"),
}

# Solid = M3 fitted inside the type, dashed = M3 fitted on all arcs.
# Both are drawn at this type's mean values of the other variables, so the two lines differ only in their coefficients
pooled = fit_model(data, MODELS["M3"])
for deprel in types:
    mask = table["deprel"] == deprel
    fig, axes = plt.subplots(1, 3, figsize=(12, 4), sharey=True)
    for ax, (column, (raw, label)) in zip(axes, VARIABLES.items()):
        # Only draw where this type has data: from its minimum to its 99th percentile
        values = np.arange(int(table.loc[mask, raw].min()), int(table.loc[mask, raw].quantile(0.99)) + 1)
        own = probability_curve(fits[(deprel, "M3")], MODELS["M3"], column, values, data[mask])
        everything = probability_curve(pooled, MODELS["M3"], column, values, data[mask])
        ax.plot(values, own * 100, color="black", linestyle="-", label=deprel)
        ax.plot(values, everything * 100, color="black", linestyle="--", label="all arcs (pooled)")
        ax.set_xlabel(label)
    axes[0].set_ylabel("Predicted head error rate (%)")
    axes[0].legend()
    fig.suptitle(f"{deprel} ({int(errors[deprel])} head errors)")
    fig.tight_layout()
    fig.savefig(config.OUT_DIR / f"regression_by_type_curves_{deprel}_{config.SPLIT}.png", dpi=200)
    plt.close(fig)