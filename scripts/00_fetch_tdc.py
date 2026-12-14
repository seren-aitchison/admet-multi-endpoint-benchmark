"""Rebuild the ADMET panel from the Therapeutics Data Commons (provenance step).

NOT run in CI: it downloads datasets from TDC. The scaffold-split CSVs it writes
(data/<endpoint>.csv with columns smiles, y, split) are committed, so the
benchmark reproduces offline from them.

Requires requirements-fetch.txt (PyTDC). Each endpoint uses TDC's standard
scaffold split (seed 42); train+valid are merged into the training set.
"""
import json
from pathlib import Path
import pandas as pd
from tdc.single_pred import ADME, Tox

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data"

PANEL = [
    (ADME, "Caco2_Wang", "regression", "Absorption"),
    (ADME, "HIA_Hou", "classification", "Absorption"),
    (ADME, "Pgp_Broccatelli", "classification", "Absorption"),
    (ADME, "Lipophilicity_AstraZeneca", "regression", "Absorption"),
    (ADME, "Solubility_AqSolDB", "regression", "Absorption"),
    (ADME, "BBB_Martins", "classification", "Distribution"),
    (ADME, "PPBR_AZ", "regression", "Distribution"),
    (ADME, "VDss_Lombardo", "regression", "Distribution"),
    (ADME, "CYP2D6_Veith", "classification", "Metabolism"),
    (ADME, "CYP3A4_Veith", "classification", "Metabolism"),
    (ADME, "CYP2C9_Veith", "classification", "Metabolism"),
    (ADME, "Half_Life_Obach", "regression", "Excretion"),
    (ADME, "Clearance_Hepatocyte_AZ", "regression", "Excretion"),
    (Tox, "hERG", "classification", "Toxicity"),
    (Tox, "AMES", "classification", "Toxicity"),
    (Tox, "DILI", "classification", "Toxicity"),
    (Tox, "LD50_Zhu", "regression", "Toxicity"),
]


def main():
    OUT.mkdir(exist_ok=True)
    manifest = []
    for mod, name, task, cat in PANEL:
        sp = mod(name=name).get_split(method="scaffold", seed=42)
        parts = []
        for part in ("train", "valid", "test"):
            df = sp[part][["Drug", "Y"]].copy()
            df["split"] = "train" if part in ("train", "valid") else "test"
            parts.append(df)
        full = pd.concat(parts, ignore_index=True).rename(
            columns={"Drug": "smiles", "Y": "y"})
        full.to_csv(OUT / f"{name}.csv", index=False)
        manifest.append({"name": name, "task": task, "category": cat,
                         "file": f"{name}.csv",
                         "n_train": int((full.split == "train").sum()),
                         "n_test": int((full.split == "test").sum())})
        print(f"wrote {name} ({task}, {cat})")
    json.dump(manifest, open(OUT / "_manifest.json", "w"), indent=2)
    print(f"{len(manifest)} endpoints saved")


if __name__ == "__main__":
    main()
