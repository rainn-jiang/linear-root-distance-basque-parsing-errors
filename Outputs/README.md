# Outputs

Every file here is produced by a script in the repository root (see the main `README.md` for the run order). The `_test` in each file name is the data split set in `b_configuration.py`; the files shipped in this folder are for the **test** split of UD_Basque-BDT.

Terms used below:

- **arc**: one word and its head (the root word and punctuation are excluded: 18,671 arcs in the test split).
- **head error**: Stanza chose the wrong head for the word (`UAS = 0`).
- **label error**: the head is right but the relation label is wrong. Head errors and label errors never overlap.
- **relation type (`deprel`)**: the main type of the GOLD relation; subtypes are merged (`obl:arg` becomes `obl`).
- **LD, RD, SL**: linear distance, root distance (a direct dependent of the root word has RD = 2) and sentence length, all computed on the gold tree.

## Data tables

### `pred_test.conllu` (from `c_run_stanza.py`)
Stanza's predictions in CoNLL-U format: the gold test file with HEAD and DEPREL replaced by Stanza's output.

### `arcs_test.csv` (from `e_arc_table.py`)
One row per arc (18,671 rows). All later analysis reads this file.

| Column | Meaning |
|---|---|
| `sentence_id` | `sent_id` of the sentence in the treebank |
| `token_id` | position of the word in the sentence |
| `linear_distance` | LD = absolute difference between the word's position and its head's position |
| `root_distance` | RD = number of steps from the word up to the root |
| `sentence_length` | number of words in the sentence (punctuation included) |
| `deprel` | main type of the gold relation |
| `UAS` | 1 if Stanza's head is correct, otherwise 0 |
| `LAS` | 1 if head and label are both correct, otherwise 0 |

### `distribution_LD_test.csv`, `distribution_RD_test.csv` (from `f_distance_distribution.py`)
How many arcs have each distance value: `distance`, `arcs`, `percentage` (share of all arcs).

### `buckets_test.csv` (from `f_bucket_and_visualisation.py`)
Error rate per distance bucket: `variable` (LD or RD), `bucket` (e.g. `1`, `5-6`, `10+`), `arcs`, `errors` (head errors), `error_rate`. Plots of the same numbers: `buckets_LD_test.png`, `buckets_RD_test.png`.

### `error_by_typetest.csv` and `deprel_errors_test.png` (from `i_mistake_per_type.py`)
One row per relation type.

| Column | Meaning |
|---|---|
| `deprel` | relation type |
| `arcs` | number of arcs of this type |
| `head_errors`, `label_errors` | number of head / label errors in this type |
| `head_error_rate`, `label_error_rate` | errors divided by `arcs` (rates within the type) |
| `share_of_arcs` | this type's share of all arcs |
| `share_of_head_errors`, `share_of_label_errors` | this type's share of all head / label errors |
| `overall_errors` | head errors + label errors |
| `share_of_overall_errors` | this type's share of all errors |

The figure shows the three error shares as bars and each type's share of all arcs as a diamond: a bar longer than its diamond means the type accounts for more errors than its frequency alone would predict.

## Regression results (from `g_regressions.py`)

Logistic regressions of head error on log(SL), log(LD) and log(RD), with standard errors clustered by sentence. Models: **M0** = SL, **M1** = SL + LD, **M2** = SL + RD, **M3** = SL + LD + RD; **M0T-M3T** are the same models plus relation type (one 0/1 variable per type; types with 30 or fewer arcs are merged into `other`).

### `regression_models_test.csv`
`model`, `predictors`, `arcs`, `log-likelihood`.

### `regression_coefficients_test.csv`
One row per model and variable (the intercept and the relation-type variables are left out).

| Column | Meaning |
|---|---|
| `coef` | logistic regression coefficient for the **natural log** of the variable |
| `odds_ratio` | `exp(coef)`: factor by which the odds of a head error change when the variable is multiplied by e (about 2.72). For the effect of **doubling** the variable use `2 ** coef` |
| `se_clustered` | standard error, clustered by sentence |
| `p` | Wald p-value based on `se_clustered` |

### `regression_equations_test.csv`
Plain text (despite the extension): one line per model with the fitted equation. For M0T-M3T the relation-type terms are summarised as `+ type effects`.

### `comparison_aic_test.csv`, `comparison_lr_tests_test.csv` (from `h_compare_regressions.py`)
- AIC table: `model`, `AIC`, `delta` = AIC minus the AIC of the best model in the same family (M0-M3, or M0T-M3T).
- Likelihood-ratio tests: `test`, `chi2`, `df`, `p`; the first four rows are for M0-M3, the last four (marked `+type`) for M0T-M3T. These p-values assume independent arcs and are therefore optimistic; the clustered Wald p-values in the coefficient table are the more trustworthy ones.

### `regression_curve_M0_test.png` ... `regression_curve_M3_test.png` (from `j_visualisation_for_regression.py`)
Predicted probability of a head error against each variable of the model, with the other variables held at their sample means. Solid line = model without relation type, dashed line = the same model with relation type.

## Regressions within relation types (from `k_regression_by_type.py`)

M0-M3 fitted separately inside each relation type that has at least 100 head errors: `advcl`, `advmod`, `cc`, `conj`, `nmod`, `nsubj`, `obj`, `obl`. The types with fewer errors are too sparse for a stable regression.

- `regression_by_type_models_test.csv`: `type`, `model`, `predictors`, `arcs`, `head_errors`, `log-likelihood`, `AIC`, `delta` (difference to the best model **within the same type**).
- `regression_by_type_coefficients_test.csv`: same columns as `regression_coefficients_test.csv`, plus `type`.
- `regression_by_type_equations_test.csv`: fitted equations, one line per type and model (plain text).
- `regression_by_type_curves_<type>_test.png`: one figure per type with three panels (SL, LD, RD). Solid line = M3 fitted inside this type, dashed line = M3 fitted on all arcs.

## Cross-language appendix (`../Cross-Language/Outputs/cross_language_ld_rd.csv`)

From `Cross-Language/cross_language_check.py`: for each of 11 treebanks (training sections, gold trees only), `language`, `sentences`, `arcs` and `spearman_rho` = Spearman rank correlation between LD and RD over all arcs.
