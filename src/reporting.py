"""Static plots and aggregate-table output (results/ holds only aggregate tables and .png figures)."""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

RESULTS_DIR = Path(__file__).resolve().parent.parent / "results"


def save_table(df: pd.DataFrame, name: str) -> Path:
    """Write an aggregate table (rows indexed by scheme / grid / setting, never by date) to results/."""
    RESULTS_DIR.mkdir(exist_ok=True)
    path = RESULTS_DIR / name
    df.to_csv(path, index=False)
    return path


def save_summary(summary: dict, name: str) -> Path:
    """Write a dictionary of aggregate scalars to results/ as JSON."""
    RESULTS_DIR.mkdir(exist_ok=True)
    path = RESULTS_DIR / name
    path.write_text(json.dumps(summary, indent=2))
    return path


def plot_convergence(table: pd.DataFrame, title: str, filename: str) -> Path:
    """Log-log plot of the global L-infinity error against h with an O(h^2) guide (Section 5)."""
    RESULTS_DIR.mkdir(exist_ok=True)
    fig, ax = plt.subplots(figsize=(5.5, 4.2))
    for scheme, marker in (("explicit", "o"), ("implicit", "s")):
        sub = table[table.scheme == scheme]
        ax.loglog(sub.h, sub.linf_error, marker + "-", label=scheme)
    first = table[table.scheme == "explicit"].iloc[-1]
    h = np.array(sorted(table.h.unique()))
    ax.loglog(h, first.linf_error * (h / first.h) ** 2, "k--", label=r"$O(h^2)$")
    ax.set_xlabel("spatial step h (log coordinates)")
    ax.set_ylabel(r"global $L^\infty$ error")
    ax.set_title(title)
    ax.legend()
    ax.grid(True, which="both", alpha=0.3)
    fig.tight_layout()
    path = RESULTS_DIR / filename
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path
