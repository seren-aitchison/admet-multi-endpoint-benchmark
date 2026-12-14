# ADMET Multi-Endpoint Benchmark

[![Reproduce pipeline](https://github.com/seren-aitchison/admet-multi-endpoint-benchmark/actions/workflows/reproduce.yml/badge.svg)](https://github.com/seren-aitchison/admet-multi-endpoint-benchmark/actions/workflows/reproduce.yml)

Which ADMET properties can actually be predicted from chemical structure, and which resist it? This repository runs **one consistent modelling recipe** — Morgan fingerprints into a random forest — across **17 ADMET endpoints spanning all five categories** (Absorption, Distribution, Metabolism, Excretion, Toxicity), each under its standard **scaffold split** from the [Therapeutics Data Commons](https://tdcommons.ai/). The result is an honest map of where a simple structure-based model works and where it does not.

## Scientific Focus & Key Takeaways

![ADMET benchmark](results/admet_benchmark.png)

Using the same fingerprint + random-forest pipeline everywhere isolates the *endpoint difficulty* rather than model tuning. Two clear regimes emerge:

**Learnable from structure**

| Endpoint | Category | Metric | Score |
| :--- | :--- | :--- | :--- |
| HIA_Hou (intestinal absorption) | Absorption | AUROC | 0.97 |
| Pgp_Broccatelli (P-gp substrate) | Absorption | AUROC | 0.92 |
| BBB_Martins (brain penetration) | Distribution | AUROC | 0.89 |
| DILI (liver injury) | Toxicity | AUROC | 0.88 |
| CYP2C9 / 2D6 / 3A4 inhibition | Metabolism | AUROC | 0.86 |
| AMES (mutagenicity) | Toxicity | AUROC | 0.84 |
| hERG (cardiotoxicity blocker) | Toxicity | AUROC | 0.82 |
| Solubility (AqSolDB) | Absorption | Spearman | 0.71 |
| Caco2 / Lipophilicity / LD50 | A / A / T | Spearman | ~0.62 |

**Hard for a structure-only model**

| Endpoint | Category | Metric | Score |
| :--- | :--- | :--- | :--- |
| VDss (volume of distribution) | Distribution | Spearman | 0.49 |
| Clearance (hepatocyte) | Excretion | Spearman | 0.42 |
| Half-life (Obach) | Excretion | Spearman | 0.41 |
| PPBR (plasma protein binding) | Distribution | Spearman | 0.41 |

**The finding:** classification endpoints and physicochemical properties are well-predicted from structure alone, while the **pharmacokinetic regression endpoints — clearance, half-life, volume of distribution, protein binding — are genuinely hard.** This matches what the field sees: PK depends on whole-body processes that a 2D fingerprint cannot capture. Every regressor still beats a mean baseline, but a Spearman of ~0.4 is an honest "weak signal", not a usable model — and the benchmark says so rather than quoting a flattering metric.

> Note: the hERG endpoint here is TDC's **binary blocker classification**, a different task and dataset from the hERG pIC50 regression trilogy ([`herg-qsar-scaffold-split`](https://github.com/seren-aitchison/herg-qsar-scaffold-split)). Seeing the same anti-target from both angles is deliberate.

## Pipeline Modules

| Script | Role |
| :--- | :--- |
| `scripts/00_fetch_tdc.py` | **Provenance only (not run in CI).** Downloads each endpoint from TDC with its scaffold split and writes the committed CSVs. |
| `scripts/01_benchmark_admet.py` | Featurizes SMILES, trains a random forest per endpoint, scores it against a baseline, writes the results table. |
| `scripts/02_plot_benchmark.py` | Draws the classification and regression panels. |
| `scripts/run_all.py` | Runs the benchmark from the committed datasets. |

## Methodological Safeguards & Caveats

* **Standard scaffold splits.** Every endpoint uses TDC's published scaffold split (seed 42), so the test set is new chemistry and the numbers are comparable to the TDC leaderboards.
* **One recipe everywhere.** Identical featurization and model across endpoints, so differences reflect the endpoint, not per-task tuning. A tuned or multi-task model would raise some scores; this is a clean, reproducible reference line.
* **Honest baselines.** Regression is compared to predicting the training mean; classifiers use balanced class weights and are read with AUROC (and AUPRC for imbalanced CYP tasks).
* **Metric choice.** Regression is summarised by Spearman (rank quality, robust to scale), with R² and MAE also recorded in the CSV.
* **Scope.** Structure-only 2D fingerprints. The weak PK results are a statement about this representation, not a claim that these endpoints are unpredictable in principle.

## Reproducibility

```
pip install -r requirements.txt
python scripts/run_all.py
```

CI reproduces every number from the **committed scaffold-split datasets**, so it needs only RDKit and scikit-learn — no TDC download. To refresh the datasets, install `requirements-fetch.txt` and run `scripts/00_fetch_tdc.py`. The random forest is seeded.

## Tests

`tests/test_claims.py` asserts the structure (all five ADMET categories, ≥15 endpoints, every score valid) and the findings: classification and physicochemical endpoints are strong, the pharmacokinetic endpoints are hard, and every regressor beats its baseline. Run with `python tests/test_claims.py` or `pytest tests/`.

## Data & caveats

* **Data: real.** All endpoints are real experimental datasets from the Therapeutics Data Commons (TDC), each a curated public ADMET dataset. The committed files hold SMILES, label, and the TDC scaffold-split assignment per molecule.
* TDC datasets carry their original licences (mostly CC BY 4.0); see [tdcommons.ai](https://tdcommons.ai/). Please cite TDC (Huang et al., *NeurIPS* 2021) if you use these data.

## Licence

Code is released under the [MIT Licence](LICENSE). To cite this repository, use [`CITATION.cff`](CITATION.cff).

The ADMET datasets are from the Therapeutics Data Commons and remain under their original licences; they are not covered by this licence.
