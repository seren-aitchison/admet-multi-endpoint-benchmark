"""Two panels: classification AUROC and regression Spearman, coloured by
ADMET category, sorted within each panel."""
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
B = pd.read_csv(ROOT / "results" / "admet_benchmark.csv")

CATS = ["Absorption", "Distribution", "Metabolism", "Excretion", "Toxicity"]
COLORS = {
    "Absorption": "#2b6cb0", "Distribution": "#2f855a", "Metabolism": "#b7791f",
    "Excretion": "#805ad5", "Toxicity": "#c53030",
}
cat_rank = {c: i for i, c in enumerate(CATS)}


def panel(ax, df, metric_label, ref, ref_label, xlim):
    df = df.sort_values(["category", "score"],
                        key=lambda s: s.map(cat_rank) if s.name == "category" else s)
    y = range(len(df))
    ax.barh(list(y), df["score"], color=[COLORS[c] for c in df["category"]])
    ax.axvline(ref, ls="--", color="#666", lw=1)
    ax.text(ref, len(df) - 0.3, f" {ref_label}", fontsize=8, color="#666", va="top")
    ax.set_yticks(list(y))
    ax.set_yticklabels(df["endpoint"], fontsize=8)
    ax.set_xlim(*xlim)
    ax.set_xlabel(metric_label)
    for i, v in zip(y, df["score"]):
        ax.text(v + (xlim[1] - xlim[0]) * 0.01, i, f"{v:.2f}", va="center", fontsize=7.5)
    ax.spines[["top", "right"]].set_visible(False)
    ax.invert_yaxis()


clf = B[B.task == "classification"].copy()
reg = B[B.task == "regression"].copy()

fig, axes = plt.subplots(1, 2, figsize=(12, 6))
panel(axes[0], clf, "Test AUROC", 0.5, "chance", (0.5, 1.02))
axes[0].set_title("Classification endpoints")
panel(axes[1], reg, "Test Spearman", 0.0, "", (0.0, 0.85))
axes[1].set_title("Regression endpoints")

handles = [plt.Rectangle((0, 0), 1, 1, color=COLORS[c]) for c in CATS]
fig.legend(handles, CATS, loc="lower center", ncol=5, frameon=False,
           bbox_to_anchor=(0.5, -0.02))
fig.suptitle("ADMET panel under scaffold splits: one fingerprint model, 17 endpoints",
             fontsize=13)
fig.tight_layout(rect=[0, 0.04, 1, 0.96])
fig.savefig(ROOT / "results" / "admet_benchmark.png", dpi=130, bbox_inches="tight")
print("Wrote results/admet_benchmark.png")
