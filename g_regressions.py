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

# Turn the arc table into a table for the regressions
# Logrithm is applied for all variables
def prepare(table):
    return pd.DataFrame({
        "error": 1 - table["UAS"],
        "log_SL": np.log(table["sentence_length"]),
        "log_LD": np.log(table["linear_distance"]),
        "log_RD": np.log(table["root_distance"]),
        "sentence": pd.factorize(table["sentence_id"])[0],
    })

# Fit one logistic regression with cluster-robust standard errors by sentence.
def fit_model(data, predictors):
    # y-intersection
    X = sm.add_constant(data[predictors])
    return sm.Logit(data["error"], X).fit(
        disp=0, cov_type="cluster", cov_kwds={"groups": data["sentence"]})

# Write a fitted model as an expression
def equation(fit):
    text = f"{fit.params['const']:.3f}"
    for term in fit.params.index[1:]:
        coef = fit.params[term]
        sign = "+" if coef >= 0 else "-"
        text += f" {sign} {abs(coef):.3f}*{term.replace('log_', 'log(')})"
    return "Logit P(error) = " + text


# Fit the regressions and save the outputs
def main():
    table = pd.read_csv(config.arcs_path())
    data = prepare(table)

    fits = {name: fit_model(data, predictors) for name, predictors in MODELS.items()}

    models = pd.DataFrame([{
        "model": name,
        "predictors": " + ".join(p.replace("log_", "") for p in MODELS[name]),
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
    } for name, fit in fits.items() for term in fit.params.index])

    equations = [f"{name}: {equation(fit)}" for name, fit in fits.items()]

    # regression_coefficients_test: coefficients for each regression equation,
    # p-values, standard errors with clustering, and odd ratios

    # regression_equations_test: regressive equations for each regression model

    # regression_models_test: model, predictors, number of arcs, log-likelihood
    config.OUT_DIR.mkdir(parents=True, exist_ok=True)
    (config.OUT_DIR / f"regression_equations_{config.SPLIT}.txt").write_text("\n".join(equations) + "\n")
    for name, result in [("models", models), ("coefficients", coefficients)]:
        result.to_csv(config.OUT_DIR / f"regression_{name}_{config.SPLIT}.csv", index=False)

    print(f"{len(table)} arcs, {data['sentence'].nunique()} sentences")
    print("\nModels:")
    print(models.to_string(index=False, float_format=lambda v: f"{v:.4f}"))
    print("\nCoefficients (standard errors clustered by sentence):")
    print(coefficients.to_string(index=False, float_format=lambda v: f"{v:.4f}"))

if __name__ == "__main__":
    main()