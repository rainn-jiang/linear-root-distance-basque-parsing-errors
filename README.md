# Linear vs. Root Distance as Predictors of Basque Dependency Parsing Errors

## What this project is about

Dependency parsers are known to make more errors on "long-distance" dependencies, but *distance* can mean two different things:

- **Linear distance (LD)**: how many words separate the head and the dependent.
- **Root distance (RD)**: how many steps lead from a word up to the root of the sentence (how deep the word sits in the tree).

This project asks **which of the two is the better predictor of dependency errors**, with sentence length (SL) as a control. 
The parser is Stanza (version 1.14.0), and we evaluate the results on the test split of the Universal Dependencies treebank UD_Basque-BDT (1,799 sentences and 18,671 word-to-word arcs). 

The question is about the evaluation measures, not about building a better parser: the analysis uses logistic regression on the parser's per-arc errors and compares models with AIC and likelihood-ratio tests, with standard errors clustered by sentence.

## Why Basque? 
Basque is a morphologically rich, agglutinative, and head-final language with flexible constituent order, 
so it is a good test of whether distance explains parsing errors outside English-like relatively-fixed word order. 

However, the question we examine is not specific to Basque: 
in a cross-language check on the gold trees of 11 UD treebanks from several language families (`Cross-Language/`), 
LD and RD are negatively correlated in every language (Spearman ρ from −0.19 for English to −0.35 for Chinese; −0.29 for Basque), 
i.e. longer arcs tend to be higher in the tree. 

The two measures overlap partially in most languages, 
and which of them is a better proxy for parsing error has to be tested separately. Here we do so for Basque only.

## Main results (test split)

|                                                                 |                                                                                                                                                                                    |
|-----------------------------------------------------------------|------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| Stanza accuracy (given gold tokens, lemmas, POS and morphology) | UAS = 0.8871, LAS = 0.8466                                                                                                                                                         |
| LD vs. RD as single predictors                                  | Both are positively associated with head errors; LD fits a much better regression (AIC difference 879)                                                                             |
| RD's contribution                                               | RD still adds independent information: when it is added to a model that already has LD, the AIC drops by a further 327                                                                                      |
| Sentence length                                                 | Its effect is no longer statistically significant once both distances are in the model: SL's coefficient drops from 0.569 to -0.166 (p = 0.079 > 0.05)                                                        |
| After controlling for relation type (26 groups)                 | The same patterns and conclusions as without relation type: LD and RD keep their signs and significance, LD's AIC lead over RD shrinks from 879 to 453, and RD still adds 249                                                                                                   |
| Errors by relation                                              | Head errors are concentrated in conj, cc, cop, advcl (head error rates 24.1%, 17.0%, 19.5%, 16.6% vs. 11.3% overall); label errors in xcomp (29.1%), compound (13.2%), obj (6.9%) and nsubj (6.8%), vs. 4.1% overall|

These are statistical associations for one parser on one treebank, so they are not causal claims. 
All numbers come from the files in `Outputs/` (see `Outputs/README.md`). 
Regressions within the eight relation types with the most head errors are fitted in `k_regression_by_type.py` (see `Outputs/README.md`).

## Scripts Used in this Study

Scripts are numbered in the order they are run. File paths and settings (split, output folder, punctuation switch) are defined in `b_configuration.py`.

**Note**: There are two scripts labelled *f*: the buckets in `f_bucket_and_visualisation.py` were chosen after looking at the distributions from `f_distance_distribution.py`.

| Script | What it does | Writes |
|---|---|---|
| `a_conllu_file.py` | CoNLL-U reader / writer | none (imported by the other scripts) |
| `b_configuration.py` | data folder, split, output folder, Stanza parameters, punctuation switch, metrics | none (imported by the other scripts) |
| `c_run_stanza.py` | Runs Stanza on the gold tokens, lemmas, POS tags, and morphology of the chosen split | `Outputs/pred_test.conllu` |
| `d_distance.py` | Functions that return LD, RD, and sentence length, respectively | none (imported by the other scripts) |
| `e_arc_table.py` | Builds the per-arc table used in all later analyses | `Outputs/arcs_test.csv` |
| `f_distance_distribution.py` | How the arcs are spread over LD and RD values | `Outputs/distribution_LD_test.csv`<br>`Outputs/distribution_RD_test.csv` |
| `f_bucket_and_visualisation.py` | Error rate per distance bucket with plots | `Outputs/buckets_test.csv`<br>`Outputs/buckets_LD_test.png`<br>`Outputs/buckets_RD_test.png` |
| `g_regressions.py` | Logistic regressions M0-M3 (SL, SL+LD, SL+RD, SL+LD+RD) and M0T-M3T (the same with control over relation type) | `Outputs/regression_models_test.csv`<br>`Outputs/regression_coefficients_test.csv`<br>`Outputs/regression_equations_test.csv` |
| `h_compare_regressions.py` | AIC and likelihood-ratio comparison of the models | `Outputs/comparison_aic_test.csv`<br>`Outputs/comparison_lr_tests_test.csv` |
| `i_mistake_per_type.py` | Head and label errors by dependency relation with a plot | `Outputs/error_by_type_test.csv`<br>`Outputs/deprel_errors_test.png` |
| `j_visualisation_for_regression.py` | Predicted error probability against SL, LD, RD for each model with and without relation type (essentially the visualisation of the ones in g) | `Outputs/regression_curve_M0_test.png`<br>`Outputs/regression_curve_M1_test.png`<br>`Outputs/regression_curve_M2_test.png`<br>`Outputs/regression_curve_M3_test.png` |
| `k_regression_by_type.py` | The regressions fitted separately within the relation types that have the most errors | `Outputs/regression_by_type_models_test.csv`<br>`Outputs/regression_by_type_coefficients_test.csv`<br>`Outputs/regression_by_type_equations_test.csv`<br>`Outputs/regression_by_type_curves_advcl_test.png`<br>`Outputs/regression_by_type_curves_advmod_test.png`<br>`Outputs/regression_by_type_curves_cc_test.png`<br>`Outputs/regression_by_type_curves_conj_test.png`<br>`Outputs/regression_by_type_curves_nmod_test.png`<br>`Outputs/regression_by_type_curves_nsubj_test.png`<br>`Outputs/regression_by_type_curves_obj_test.png`<br>`Outputs/regression_by_type_curves_obl_test.png` |
| `l_paper_tables.py` | Formats the results into the tables of the paper (selecting, rounding and formatting only; nothing is fitted) | `Outputs/paper_table_1_models_test.csv`<br>`Outputs/paper_table_1b_lr_tests_test.csv`<br>`Outputs/paper_table_2_coefficients_test.csv`<br>`Outputs/paper_table_A1_all_coefficients_test.csv`<br>`Outputs/paper_table_A2_by_type_test.csv` |
| `m_figure_fit_check.py` | Checks how well M3 fits: for every value of LD and of RD (no buckets), the observed error rate against the average error rate that M3 predicts for the arcs with this value (uses the models of `g_regressions.py`). The figures show only the values with at least 30 arcs | `Outputs/figure_fit_check_M3_LD_test.png`<br>`Outputs/figure_fit_check_M3_RD_test.png`<br>`Outputs/figure_fit_check_M3_test.csv` |
| `n_figure_suppression.py` | Shows that the two distances suppress each other: the effect of each distance when it is the only distance in the model (M1 for LD, M2 for RD) and when the other distance is also in the model (M3), for all arcs and for each relation type, in two side-by-side panels | `Outputs/figure_suppression_test.png` |
| `o_descriptive_statistics.py` | Describes the three variables of the arc table: the smallest, the median and the largest value of LD, RD and SL | `Outputs/descriptive_statistics_test.csv` |
| `p_figure_head_errors_by_type.py` | Draws the head errors by dependency type for the paper: the share of all head errors that falls on each type against the share of all arcs that the type makes up (the same plot as `i_mistake_per_type.py`, but with head errors only) | `Outputs/figure_head_errors_by_type_test.png` |

Other folders: `UD_Basque-BDT/` (the treebank), `Outputs/` (all results for the test split), `Cross-Language/` (cross-language check script, data, and results).

## Cross-Language check (a separate mini-experiment)

`Cross-Language/` is kept apart from the main pipeline on purpose: it is a small, self-contained experiment that asks only whether LD and RD are related in the same way in other languages, to show that the question is not specific to Basque (see "Why Basque?").

- **Data**: the training splits of 11 UD treebanks (listed under "Data"), gold trees only.
- **Script**: `Cross-Language/cross_language_check.py` computes LD and RD for every arc with the same rules as `d_distance.py` (the root word and punctuation are excluded) and reports the Spearman correlation between them.
- **Result**: `Cross-Language/Outputs/cross_language_ld_rd.csv` (`language`, `sentences`, `arcs`, `spearman_rho`). The correlation is negative in all 11 languages, from −0.19 (English) to −0.35 (Chinese); it is −0.29 for Basque.
- **Status**: the table was produced with an earlier version of the helper scripts. The script is kept as a record of how it was computed and is not part of the run order below, so it is not guaranteed to run unchanged with the current files.

## How to run

Use Python 3 (see "Platform notes"). Run every command **from the repository root**.

```bash
python -m venv .venv

# If Windows: .venv\Scripts\activate
source .venv/bin/activate     
       
python c_run_stanza.py               
python e_arc_table.py                
python f_distance_distribution.py
python f_bucket_and_visualisation.py
python g_regressions.py
python h_compare_regressions.py
python i_mistake_per_type.py
python j_visualisation_for_regression.py
python k_regression_by_type.py
python l_paper_tables.py
python m_figure_fit_check.py
python n_figure_suppression.py
python o_descriptive_statistics.py
python p_figure_head_errors_by_type.py
```

## Data
- **UD_Basque-BDT** (in `UD_Basque-BDT/`): https://github.com/UniversalDependencies/UD_Basque-BDT with unchanged license.
- **Cross-Language treebanks** (in `Cross-Language/`): the training splits of the English (EWT), Spanish (GSD), German (GSD), Russian (GSD), Finnish (TDT), Hungarian (Szeged), Japanese (GSD), Chinese (GSD), Hindi (HDTB), Turkish (IMST), and Basque (BDT) UD treebanks, and each of them can be downloaded through GitHub.
- **Parser predictions** (`Outputs/pred_test.conllu`): Stanza Basque dependency parser (version 1.14.0) 
- **Results** (`Outputs/`): every table and figure in the analysis are documented in [`Outputs/README.md`](Outputs/README.md).

## Platform
- Developed on macOS (Apple silicon) with Python 3.14,
- The scripts use only `pathlib` paths relative to the repository root, i.e. we do not use any absolute path.



