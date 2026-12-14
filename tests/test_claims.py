"""Claim tests for the ADMET multi-endpoint benchmark.

Checks structure and headline findings against the regenerated table. Thresholds
absorb small cross-platform variation in the random forest while pinning the
qualitative story.

    python tests/test_claims.py     # or: pytest tests/
"""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
B = pd.read_csv(ROOT / "results" / "admet_benchmark.csv")


def by(name):
    return B[B.endpoint == name].iloc[0]


def test_panel_covers_all_five_admet_categories():
    assert set(B.category) == {"Absorption", "Distribution", "Metabolism",
                               "Excretion", "Toxicity"}
    assert len(B) >= 15


def test_every_endpoint_has_a_valid_score():
    assert B["score"].notna().all()
    clf = B[B.task == "classification"]
    reg = B[B.task == "regression"]
    assert (clf["score"] > 0.5).all()
    assert (reg["score"] > 0.0).all()


def test_classification_endpoints_are_strong():
    for ep in ("HIA_Hou", "Pgp_Broccatelli", "BBB_Martins", "DILI", "AMES",
               "CYP2D6_Veith", "CYP3A4_Veith", "CYP2C9_Veith", "hERG"):
        assert by(ep)["score"] > 0.78, ep


def test_physchem_regression_is_learnable():
    for ep in ("Solubility_AqSolDB", "Lipophilicity_AstraZeneca", "Caco2_Wang",
               "LD50_Zhu"):
        assert by(ep)["score"] > 0.55, ep


def test_pharmacokinetic_endpoints_are_hard():
    for ep in ("PPBR_AZ", "Half_Life_Obach", "Clearance_Hepatocyte_AZ", "VDss_Lombardo"):
        assert by(ep)["score"] < 0.55, ep


def test_models_beat_the_regression_baseline():
    reg = B[B.task == "regression"]
    assert (reg["mae"] < reg["baseline_mae"]).all()


if __name__ == "__main__":
    import traceback
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    failed = 0
    for t in tests:
        try:
            t(); print(f"PASS {t.__name__}")
        except AssertionError:
            failed += 1; print(f"FAIL {t.__name__}"); traceback.print_exc()
    print(f"\n{len(tests)-failed}/{len(tests)} claim tests passed")
    raise SystemExit(1 if failed else 0)
