"""Benchmark a single, consistent modelling recipe across the whole ADMET panel.

For every endpoint: featurize SMILES as Morgan fingerprints, train a random
forest (regressor or classifier) on the scaffold-split training set, and score
it on the scaffold test set against a trivial baseline (predict the mean for
regression, predict prevalence for classification). The point is an honest map
of which ADMET properties are learnable from structure and which are not.

Reads data/*.csv (committed SMILES + label + split) and data/_manifest.json;
writes results/admet_benchmark.csv.
"""
from pathlib import Path
import json
import numpy as np
import pandas as pd
from rdkit import Chem
from rdkit.Chem import rdFingerprintGenerator
from rdkit import RDLogger
from sklearn.ensemble import RandomForestRegressor, RandomForestClassifier
from sklearn.metrics import (mean_absolute_error, r2_score, roc_auc_score,
                             average_precision_score)
from scipy.stats import spearmanr

RDLogger.DisableLog("rdApp.*")
SEED = 42
N_BITS, RADIUS = 2048, 2
ROOT = Path(__file__).resolve().parents[1]
_GEN = rdFingerprintGenerator.GetMorganGenerator(radius=RADIUS, fpSize=N_BITS)


def featurize(smiles):
    rows, keep = [], []
    for i, smi in enumerate(smiles):
        m = Chem.MolFromSmiles(smi)
        if m is not None:
            rows.append(np.array(_GEN.GetFingerprint(m), dtype=np.int8))
            keep.append(i)
    return np.vstack(rows), np.array(keep)


def benchmark_regression(Xtr, ytr, Xte, yte):
    model = RandomForestRegressor(n_estimators=300, max_features="sqrt",
                                  n_jobs=-1, random_state=SEED)
    model.fit(Xtr, ytr)
    pred = model.predict(Xte)
    base = np.full_like(yte, ytr.mean())
    return {
        "metric": "spearman",
        "score": round(float(spearmanr(yte, pred).statistic), 4),
        "mae": round(float(mean_absolute_error(yte, pred)), 4),
        "r2": round(float(r2_score(yte, pred)), 4),
        "baseline_mae": round(float(mean_absolute_error(yte, base)), 4),
    }


def benchmark_classification(Xtr, ytr, Xte, yte):
    model = RandomForestClassifier(n_estimators=300, max_features="sqrt",
                                   n_jobs=-1, random_state=SEED, class_weight="balanced")
    model.fit(Xtr, ytr)
    proba = model.predict_proba(Xte)[:, 1]
    prevalence = float(ytr.mean())
    return {
        "metric": "auroc",
        "score": round(float(roc_auc_score(yte, proba)), 4),
        "auprc": round(float(average_precision_score(yte, proba)), 4),
        "r2": None,
        "baseline_mae": None,
        "prevalence": round(prevalence, 4),
    }


def main():
    manifest = json.load(open(ROOT / "data" / "_manifest.json"))
    rows = []
    for ep in manifest:
        df = pd.read_csv(ROOT / "data" / ep["file"])
        tr = df[df.split == "train"]
        te = df[df.split == "test"]
        Xtr, ktr = featurize(tr["smiles"].tolist())
        Xte, kte = featurize(te["smiles"].tolist())
        ytr = tr["y"].to_numpy()[ktr]
        yte = te["y"].to_numpy()[kte]
        if ep["task"] == "regression":
            m = benchmark_regression(Xtr, ytr, Xte, yte)
        else:
            m = benchmark_classification(Xtr, ytr.astype(int), Xte, yte.astype(int))
        row = {"endpoint": ep["name"], "category": ep["category"],
               "task": ep["task"], "n_train": len(ytr), "n_test": len(yte),
               **m}
        rows.append(row)
        print(f"  {ep['category']:12s} {ep['name']:28s} {m['metric']} {m['score']:.3f}")

    out = pd.DataFrame(rows)
    # stable column order
    cols = ["endpoint", "category", "task", "n_train", "n_test", "metric", "score",
            "r2", "mae", "baseline_mae", "auprc", "prevalence"]
    out = out[[c for c in cols if c in out.columns]]
    (ROOT / "results").mkdir(exist_ok=True)
    out.to_csv(ROOT / "results" / "admet_benchmark.csv", index=False)
    print("\n" + out.to_string(index=False))
    print(f"\n{len(out)} endpoints across {out.category.nunique()} ADMET categories")
    print("Wrote results/admet_benchmark.csv")


if __name__ == "__main__":
    main()
