# This file is to turn the result tables into the tables of the paper.
# It only selects, rounds and formats the numbers: nothing is fitted here.

import pandas as pd
import b_configuration as config

# Read one result table
def read(name):
    return pd.read_csv(config.OUT_DIR / f"{name}_{config.SPLIT}.csv")

# p-values below 0.001 are written as <0.001
def format_p(p):
    return "<0.001" if p < 0.001 else f"{p:.3f}"

# The doubling effect with its 95% interval, e.g. 2.21 [2.09, 2.34]
def with_interval(row):
    return f"{row['doubling']:.2f} [{row['doubling_low']:.2f}, {row['doubling_high']:.2f}]"

# One row per model and variable
def format_coefficients(coefficients):
    return pd.DataFrame({
        "model": coefficients["model"],
        "variable": coefficients["term"].str.replace("log_", ""),
        "coef": coefficients["coef"].round(3),
        "se": coefficients["se_clustered"].round(3),
        "doubling": coefficients.apply(with_interval, axis=1),
        "p": coefficients["p"].map(format_p),
    })

# Table 1: the models, their number of parameters (k), AIC and the AIC difference to the best model of the same family
table1 = read("regression_models").merge(read("comparison_aic"), on="model")
# AIC = -2 * log-likelihood + 2 * k, so k = (AIC + 2 * log-likelihood) / 2
table1["k"] = ((table1["AIC"] + 2 * table1["log-likelihood"]) / 2).round().astype(int)
table1 = table1[["model", "predictors", "k", "AIC", "delta"]].round({"AIC": 1, "delta": 1})

# Table 1b: the likelihood-ratio tests, without and with relation type
lr = read("comparison_lr_tests")
table1b = pd.DataFrame({
    "test": lr["test"].str.removesuffix(" +type"),
    "with_type": lr["test"].str.endswith("+type").map({True: "yes", False: "no"}),
    "chi2": lr["chi2"].round(1),
    "p": lr["p"].map(format_p),
})

# Table 2: M3 and M3T. Table A1 (appendix): all models
all_coefficients = format_coefficients(read("regression_coefficients"))
table2 = all_coefficients[all_coefficients["model"].isin(["M3", "M3T"])]

# Table A2 (appendix): M3 fitted inside each relation type, the type with most head errors first
by_type_models = read("regression_by_type_models")
by_type_coefficients = read("regression_by_type_coefficients")

counts = by_type_models[by_type_models["model"] == "M3"].set_index("type")[["arcs", "head_errors"]]
counts["error_rate (%)"] = (100 * counts["head_errors"] / counts["arcs"]).round(1)

m3 = by_type_coefficients[by_type_coefficients["model"] == "M3"].copy()
m3["text"] = m3.apply(with_interval, axis=1)
effects = m3.pivot(index="type", columns="term", values="text")

table_a2 = counts.join(effects[["log_LD", "log_RD"]])
table_a2 = table_a2.rename(columns={"log_LD": "LD doubling", "log_RD": "RD doubling"})
table_a2 = table_a2.sort_values("head_errors", ascending=False).reset_index()

# Outputs
tables = {
    "paper_table_1_models": table1,
    "paper_table_1b_lr_tests": table1b,
    "paper_table_2_coefficients": table2,
    "paper_table_A1_all_coefficients": all_coefficients,
    "paper_table_A2_by_type": table_a2,
}
for name, table in tables.items():
    table.to_csv(config.OUT_DIR / f"{name}_{config.SPLIT}.csv", index=False)
    print(f"\n{name}")
    print(table.to_string(index=False))
