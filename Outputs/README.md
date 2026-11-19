# Outputs

This file serves as a guidance when reading the output files. The `test` in each file name is the data split set in `b_configuration.py`; the files shipped in this folder are for the **test** split of UD_Basque-BDT.


## Data Tables

### `pred_test.conllu` (from `c_run_stanza.py`)
Stanza's predictions in CoNLL-U format

### `arcs_test.csv` (from `e_arc_table.py`)
One row per arc (18,671 rows). All later analysis reads this file.

| Column | Meaning |
|---|---|
| `sentence_id` | `sent_id` of the sentence in the treebank |
| `token_id` | position of the word in the sentence |
| `linear_distance` | LD  |
| `root_distance` | RD  |
| `sentence_length` | number of words in the sentence (punctuation included) |
| `deprel` | dependency type |
| `UAS` | 1 if Stanza's head is correct, otherwise 0 |
| `LAS` | 1 if head and label are both correct, otherwise 0 |

### `distribution_LD_test.csv`, `distribution_RD_test.csv` (from `f_distance_distribution.py`)
It answers the question how many arcs have each distance value.
| Column | Meaning |
|---|---|
|`distance`| RD or LD |
|`arcs`| number of arcs that have such distance value |
|`percentage`|share of all arcs|


### `buckets_test.csv` (from `f_bucket_and_visualisation.py`)
Error rate per distance bucket: `variable` (LD or RD), `bucket` (e.g. `1`, `5-6`, `10+`), `arcs`, `errors` (head errors), `error_rate`. Plots of the same numbers: `buckets_LD_test.png`, `buckets_RD_test.png`.

### `error_by_type_test.csv` and `deprel_errors_test.png` (from `i_mistake_per_type.py`)
One row per relation type.

| Column | Meaning |
|---|---|
| `deprel` | dependency type |
| `arcs` | number of arcs of this type |
| `head_errors`, `label_errors` | number of head / label errors in this type |
| `head_error_rate`, `label_error_rate` | errors divided by `arcs` (rates within the type) |
| `share_of_arcs` | this type's share of all arcs |
| `share_of_head_errors`, `share_of_label_errors` | this type's share of all head / label errors |
| `overall_errors` | head errors + label errors |
| `share_of_overall_errors` | this type's errors share of all errors |

The figure shows the three error shares as bars and each type's share of all arcs as a diamond: a bar longer than its diamond means it is the type itself accounts for more errors.

## Regression results (from `g_regressions.py`)

Logistic regressions of head error on log(SL), log(LD) and log(RD), with standard errors clustered by sentence. Models: **M0** = SL, **M1** = SL + LD, **M2** = SL + RD, **M3** = SL + LD + RD; **M0T-M3T** are the same models with the control over dependency type (one 0/1 variable per type; types with 30 or fewer arcs are merged into `other`).

### `regression_models_test.csv`

| Column | Meaning |
|---|---|
| `model` | Model name: `M0`-`M3` and `M0T`-`M3T` |
| `predictors` | Variables in the model: SL (sentence length), LD (linear distance), RD (root distance); `+ type` means the dependency-type variables are included |
| `arcs` | Number of arcs the model was fitted on (18,671 for every model) |
| `log-likelihood` | Log of the likelihood of the data under the fitted model.  It is the input for the AIC and the likelihood-ratio tests in `comparison_aic_test.csv` and `comparison_lr_tests_test.csv` |

The models:

| `model` | `predictors` | Number of parameters (not stored in the file) |
|---|---|---|
| `M0` | SL | 2 |
| `M1` | SL + LD | 3 |
| `M2` | SL + RD | 3 |
| `M3` | SL + LD + RD | 4 |
| `M0T` - `M3T` | the same as `M0` - `M3`, plus `type` | 27, 28, 28, 29 (25 more than `M0` - `M3`) |

The number of parameters counts the intercept. The log-likelihood always improves when variables are added, so models should be compared with the AIC, which penalises extra parameters, and not with the log-likelihood alone.

### `regression_coefficients_test.csv`

| Column | Meaning |
|---|---|
| `coef` | logistic regression coefficient for the **natural log** of the variable |
| `odds_ratio` | odds_ratio = exp(coef): how many times higher the odds of a head error become when the variable is multiplied by 2.72. |
| `se_clustered` | standard error, clustered by sentence |
| `p` | Wald p-value based on `se_clustered` |
| `doubling` | `2 ** coef`: factor by which the odds of a head error are multiplied when the variable doubles |
| `doubling_low`, `doubling_high` | 95% interval of `doubling`: `2 ** (coef -/+ 1.96 * se_clustered)` |

### `regression_equations_test.csv`
Write the regressions in the equation format.

### `comparison_aic_test.csv` (from `h_compare_regressions.py`)
- AIC table: `model`, `AIC`, `delta` = AIC minus the AIC of the best model in the same family (M0-M3, or M0T-M3T).

### `comparison_lr_tests_test.csv` (from `h_compare_regressions.py`)
- Likelihood-ratio tests: `test`, `chi2`, `df`, `p`; the first four rows are for M0-M3, the last four (marked `+type`) for M0T-M3T.

### `regression_curve_M0_test.png` ... `regression_curve_M3_test.png` (from `j_visualisation_for_regression.py`)
Visualisation of each regression. The vertical axis is always the error rate, while the horizontal axis is the variable we are changing. The other variables are held at their sample means, and the curves cover the range of the data (from the smallest value to the 99th percentile of the variable). Solid lines are without type, while dashed lines are with types.

## Regressions within relation types (from `k_regression_by_type.py`)

M0-M3 fitted separately inside each relation type that has at least 100 head errors: `advcl`, `advmod`, `cc`, `conj`, `nmod`, `nsubj`, `obj`, `obl`.

We are doing the same thing as what we did in `h_compare_regressions.py` and `j_visualisation_for_regression.py`. The only difference is that all models now are not controlling types as we are regressing within types.

- `regression_by_type_models_test.csv`: `type`, `model`, `predictors`, `arcs`, `head_errors`, `log-likelihood`, `AIC`, `delta` (difference to the best model **within the same type**).
- `regression_by_type_coefficients_test.csv`: same columns as `regression_coefficients_test.csv`, plus `type`.
- `regression_by_type_equations_test.csv`: fitted equations, one line per type and model (plain text).
- `regression_by_type_curves_<type>_test.png`: one figure per type with three panels (SL, LD, RD). Solid line = M3 fitted inside this type, dashed line = M3 fitted on all arcs. Both lines are drawn at this type's mean values of the other variables and over this type's range of values, so they differ only in their coefficients.

## Descriptive statistics (from `o_descriptive_statistics.py`)

### `descriptive_statistics_test.csv`
The smallest, the median and the largest value of each variable of `arcs_test.csv`.

| Column | Meaning |
|---|---|
| `variable` | LD (linear distance), RD (root distance) or SL (sentence length) |
| `min`, `median`, `max` | smallest, median and largest value over all arcs |

## Tables for the paper (from `l_paper_tables.py`)

Formatted copies of the results above. Nothing new is fitted: numbers are selected, rounded and written as text (p-values below 0.001 are written `<0.001`).

- `paper_table_1_models_test.csv`: one row per model. `model`, `predictors`, `k` (number of parameters, including the intercept; computed from `AIC = -2 * log-likelihood + 2 * k`), `AIC`, `delta` (AIC minus the AIC of the best model in the same family, M0-M3 or M0T-M3T).
- `paper_table_1b_lr_tests_test.csv`: the likelihood-ratio tests. `test`, `with_type` (`yes` = the test uses the models with relation type), `chi2`, `p`.
- `paper_table_2_coefficients_test.csv`: M3 and M3T only. `model`, `variable` (SL, LD or RD), `coef`, `se` (clustered standard error), `doubling` (the effect of doubling the variable with its 95% interval, written as `2.21 [2.09, 2.34]`), `p`.
- `paper_table_A1_all_coefficients_test.csv`: the same columns as Table 2, for all eight models.
- `paper_table_A2_by_type_test.csv`: one row per relation type of `k_regression_by_type.py`, the type with the most head errors first. `type`, `arcs`, `head_errors`, `error_rate (%)` (head errors divided by arcs), `LD doubling` and `RD doubling` (from M3 fitted inside the type, written as in Table 2).

## Figures for the paper

### `figure_fit_check_M3_LD_test.png`, `figure_fit_check_M3_RD_test.png` and `figure_fit_check_M3_test.csv` (from `m_figure_fit_check.py`)
Checks whether M3 reproduces the error rates in the data, with one figure for LD and one for RD. For every value of the distance (no buckets), the figure shows the observed head error rate (solid line) and the average head error probability that M3 predicts for the arcs with this value (dashed line). A gap between the two lines means that the shape of the model does not match the data at that value. The figures show only the values with at least 30 arcs (`MIN_NUM_ARCS` in `g_regressions.py`), because a rate over a handful of arcs is only noise; the csv keeps all values. Columns of the csv: `variable` (LD or RD), `distance`, `arcs`, `errors`, `error_rate` (observed), `predicted`, `difference` (`predicted` minus `error_rate`).

### `figure_suppression_test.png` (from `n_figure_suppression.py`)
Shows that LD and RD suppress each other. There is one panel per distance (left: RD, right: LD) and both panels share the same y axis. Each line is one set of arcs: the thick black line is all arcs, the grey lines are the relation types of `k_regression_by_type.py`. The left end is the effect of doubling the distance when it is the only distance in the model (M2 for RD, M1 for LD), the right end is the same effect when the other distance is also in the model (M3). The effect is the factor by which the odds of a head error are multiplied (log scale); the dotted line at 1 means no effect, so a line that starts below it has the opposite direction when the distance is alone. The effect of RD changes much more than the effect of LD.

### `figure_head_errors_by_type_test.png` (from `p_figure_head_errors_by_type.py`)
Head errors by dependency type, read from `error_by_type_test.csv`. Each bar is the share of all head errors that falls on this type; each diamond is the share of all arcs that the type makes up. A bar longer than its diamond means the type accounts for more head errors than its frequency alone would predict. It is the head-error panel of `deprel_errors_test.png` drawn on its own.
