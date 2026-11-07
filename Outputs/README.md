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

### `error_by_typetest.csv` and `deprel_errors_test.png` (from `i_mistake_per_type.py`)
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


### `regression_coefficients_test.csv`

| Column | Meaning |
|---|---|
| `coef` | logistic regression coefficient for the **natural log** of the variable |
| `odds_ratio` | odds_ratio = exp(coef): how many times higher the odds of a head error become when the variable is multiplied by 2.72. |
| `se_clustered` | standard error, clustered by sentence |
| `p` | Wald p-value based on `se_clustered` |

### `regression_equations_test.csv`
Write the regressions in the equation format.

### `comparison_aic_test.csv` (from `h_compare_regressions.py`)
- AIC table: `model`, `AIC`, `delta` = AIC minus the AIC of the best model in the same family (M0-M3, or M0T-M3T).

### `comparison_lr_tests_test.csv` (from `h_compare_regressions.py`)
- Likelihood-ratio tests: `test`, `chi2`, `df`, `p`; the first four rows are for M0-M3, the last four (marked `+type`) for M0T-M3T.

### `regression_curve_M0_test.png` ... `regression_curve_M3_test.png` (from `j_visualisation_for_regression.py`)
Visualisation of each regression. The vertical axis is always the error rate, while the horizontal axis is the variable we are changing. Solid lines are without type, while dashed lines are with types

## Regressions within relation types (from `k_regression_by_type.py`)

M0-M3 fitted separately inside each relation type that has at least 100 head errors: `advcl`, `advmod`, `cc`, `conj`, `nmod`, `nsubj`, `obj`, `obl`.

We are doing the same thing as what we did in `h_compare_regressions.py` and `j_visualisation_for_regression.py`. The only difference is that all models now are not controlling types as we are regressing within types.
Another difference is in visualisation: dashed lines are M0 -- M3 without controlling types for all arcs

