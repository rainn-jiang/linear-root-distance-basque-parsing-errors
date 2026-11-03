# This file is used to compare the four models in g_regressions.py

import pandas as pd
import b_configuration as config
from g_regressions import prepare, fit_model, MODELS, add_type_models
from scipy.stats import chi2

table = pd.read_csv(config.arcs_path())
data = prepare(table)
add_type_models(data)

# We are getting the regressions again
fits = {name: fit_model(data, predictors) for name, predictors in MODELS.items()}

# We are calculating AIC and making a table for it
rows = []
for name, fit in fits.items():
    rows.append({"model": name, "AIC": -2 * fit.llf + 2 * len(fit.params)})

# Difference btw each one and the one with the smallest value
aic = pd.DataFrame(rows)
with_type = aic["model"].str.endswith("T")
aic["delta"] = aic["AIC"] - aic.groupby(with_type)["AIC"].transform("min")

# We are doing likelihood-ratio test to see the necessity of adding each variable
tests = [
    ("LD added to SL",    "M0", "M1"),
    ("RD added to SL",    "M0", "M2"),
    ("RD added to SL+LD", "M1", "M3"),
    ("LD added to SL+RD", "M2", "M3"),
]

rows = []
for suffix in ["", "T"]:
    for label, small, big in tests:
        stat = 2 * (fits[big + suffix].llf - fits[small + suffix].llf)
        df = 1
        p = chi2.sf(stat, 1)
        rows.append({"test": label + (" +type" if suffix else ""), "chi2": stat, "df": df, "p": p})
likelihood_ratio = pd.DataFrame(rows)
print(likelihood_ratio)

# Outputs
config.OUT_DIR.mkdir(parents=True, exist_ok=True)
aic.to_csv(config.OUT_DIR / f"comparison_aic_{config.SPLIT}.csv", index=False)
likelihood_ratio.to_csv(config.OUT_DIR / f"comparison_lr_tests_{config.SPLIT}.csv", index=False)

# We are checking with variables are highly correlated
# If so, we need to do a VIF test
print(data[["log_SL", "log_LD", "log_RD"]].corr())

