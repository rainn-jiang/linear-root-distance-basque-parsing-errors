# This file is implemented to fit the logistic regressions that explain Stanza's head errors.

import numpy as np
import pandas as pd
import statsmodels.api as sm
import b_configuration as config

# The four models and their variables
MODELS = {
    "M0": ["log_SL"],
    "M1": ["log_SL", "log_LD"],
    "M2": ["log_SL", "log_RD"],
    "M3": ["log_SL", "log_LD", "log_RD"],
}
# Each category of dependency should have at least 30 arcs
MIN_NUM_ARCS = 30

# Turn the arc table into a table for the regressions
# Logrithm is applied for all variables
def prepare(table):
    type_counts = table["deprel"].value_counts()
    rare_types = type_counts[type_counts <= MIN_NUM_ARCS].index
    deprel = table["deprel"].replace(rare_types, "other")
    data = pd.DataFrame({
        "error": 1 - table["UAS"],
        "log_SL": np.log(table["sentence_length"]),
        "log_LD": np.log(table["linear_distance"]),
        "log_RD": np.log(table["root_distance"]),
        "sentence": pd.factorize(table["sentence_id"])[0],
    })
    # For thc corresponding dependency type, "1" is assigned, the rest are "0"
    types = pd.get_dummies(deprel, prefix="type", drop_first=True, dtype=float)
    return pd.concat([data, types], axis=1)

# Fit one logistic regression with cluster-robust standard errors by sentence.
def fit_model(data, predictors):
    # y-intersection
    X = sm.add_constant(data[predictors])
    return sm.Logit(data["error"], X).fit(
        disp=0, cov_type="cluster", cov_kwds={"groups": data["sentence"]})

# Effect of doubling one variable: the odds are multiplied by 2 ** coef
# The 95% interval is coef +- 1.96 clustered standard errors, then transformed in the same way
def doubling(fit, term):
    coef, se = fit.params[term], fit.bse[term]
    return {
        "doubling": 2 ** coef,
        "doubling_low": 2 ** (coef - 1.96 * se),
        "doubling_high": 2 ** (coef + 1.96 * se),
    }

# Write a fitted model as an expression
def equation(fit):
    text = f"{fit.params['const']:.3f}"
    for term in fit.params.index[1:]:
        if term.startswith("type_"):  # skip the type dummies
            continue
        coef = fit.params[term]
        sign = "+" if coef >= 0 else "-"
        text += f" {sign} {abs(coef):.3f}*{term.replace('log_', 'log(')})"
    if any(t.startswith("type_") for t in fit.params.index):
        text += " + type effects"
    return "Logit P(error) = " + text

# Add M0T-M3T
def add_type_models(data):
    type_cols = [c for c in data.columns if c.startswith("type_")]
    for name in list(MODELS):
        MODELS[name + "T"] = MODELS[name] + type_cols

# Fit the regressions and save the outputs
def main():
    table = pd.read_csv(config.arcs_path())
    data = prepare(table)

    type_cols = [c for c in data.columns if c.startswith("type_")]
    for name in list(MODELS):
        MODELS[name + "T"] = MODELS[name] + type_cols

    fits = {name: fit_model(data, predictors) for name, predictors in MODELS.items()}

    models = pd.DataFrame([{
        "model": name,
        "predictors": " + ".join(p.replace("log_", "") for p in MODELS[name] if not p.startswith("type_"))
                      + (" + type" if name.endswith("T") else ""),
        "arcs": int(fit.nobs),
        "log-likelihood": fit.llf,
    } for name, fit in fits.items()])

    coefficients = pd.DataFrame([{
        "model": name,
        "term": term,
        "coef": fit.params[term],
        "odds_ratio": np.exp(fit.params[term]),
        "se_clustered": fit.bse[term],
        "p": fit.pvalues[term],
        **doubling(fit, term),
    } for name, fit in fits.items() for term in fit.params.index if term != "const" and not term.startswith("type_")])

    equations = [f"{name}: {equation(fit)}" for name, fit in fits.items()]

    # regression_coefficients_test: coefficients for each regression equation,
    # p-values, standard errors with clustering, and odd ratios

    # regression_equations_test: regressive equations for each regression model

    # regression_models_test: model, predictors, number of arcs, log-likelihood
    config.OUT_DIR.mkdir(parents=True, exist_ok=True)
    (config.OUT_DIR / f"regression_equations_{config.SPLIT}.csv").write_text("\n".join(equations) + "\n")
    for name, result in [("models", models), ("coefficients", coefficients)]:
        result.to_csv(config.OUT_DIR / f"regression_{name}_{config.SPLIT}.csv", index=False)

    print(f"{len(table)} arcs, {data['sentence'].nunique()} sentences")
    print("\nModels:")
    print(models.to_string(index=False, float_format=lambda v: f"{v:.4f}"))
    print("\nCoefficients (standard errors clustered by sentence):")
    print(coefficients.to_string(index=False, float_format=lambda v: f"{v:.4f}"))

if __name__ == "__main__":
    main()