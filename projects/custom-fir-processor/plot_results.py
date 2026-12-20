#!/usr/bin/env python3
"""Plot the submitted FIR results; does not execute the hardware toolchain."""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator

ROOT = Path(__file__).resolve().parent
SITE = ROOT.parents[1]
OUT = SITE / "public/images/assp"
DATA = SITE / "public/data/assp"
BG, WHITE, MUTED, GRID = "#111114", "#f3f1ef", "#aaa9b2", "#35353d"
RED, GREY = "#ff4b45", "#72737f"
plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 19,
    "text.color": WHITE,
    "axes.labelcolor": MUTED,
    "xtick.color": MUTED,
    "ytick.color": WHITE,
    "svg.fonttype": "none",
    "svg.hashsalt": "devinda-fir-2026",
})


def load(name):
    return json.loads((ROOT / "evidence" / name).read_text())


def axes_style(ax):
    ax.set_facecolor(BG)
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.set_axisbelow(True)
    ax.grid(axis="x", color=GRID, linewidth=0.8)
    ax.tick_params(axis="both", length=0, pad=15)


def save(fig, name, title, description):
    fig.savefig(OUT / name, facecolor=BG, metadata={
        "Title": title, "Description": description,
        "Creator": "Devinda Kulatunge portfolio, Matplotlib",
        "Date": None,
    })
    plt.close(fig)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    DATA.mkdir(parents=True, exist_ok=True)
    firmac = load("firmac-results.json")
    interconnect = load("interconnect-results.json")
    power = load("power-results.json")
    combined = {
        "source": "ASSP submission, Devinda Kulatunge, 29 November 2026",
        "firmac_O2": firmac,
        "interconnect_O3": interconnect,
        "postfit_power": power,
    }
    (DATA / "fir-processor-results.json").write_text(json.dumps(combined, indent=2) + "\n")

    scalar = firmac["scalar"]["FILTER_CYCLES"]
    custom = firmac["custom"]["FILTER_CYCLES"]
    reduction = 100 * (1 - custom / scalar)
    fig = plt.figure(figsize=(16, 8), dpi=100, facecolor=BG)
    fig.text(0.06, 0.88, "FIRMAC / FILTER EXECUTION", color=RED, fontsize=18, weight="bold")
    fig.text(0.06, 0.78, f"{reduction:.1f}% fewer cycles", fontsize=39, weight="bold")
    fig.text(0.06, 0.705, "Same processor · Same compiler settings · Exact output match", fontsize=18, color=MUTED)
    ax = fig.add_axes([0.18, 0.24, 0.72, 0.34])
    values = [scalar / 1e6, custom / 1e6]
    ax.barh([1, 0], values, height=0.46, color=[GREY, RED], zorder=3)
    ax.set_yticks([1, 0], ["Scalar", "FIRMAC"])
    ax.set_xlim(0, 6)
    ax.set_ylim(-0.65, 1.65)
    ax.xaxis.set_major_locator(MultipleLocator(1))
    ax.set_xlabel("Filter payload cycles (millions)", fontsize=17, labelpad=19)
    axes_style(ax)
    for y, value, count in zip([1, 0], values, [scalar, custom]):
        ax.text(value - 0.12, y, f"{count:,}", ha="right", va="center", fontsize=23, weight="bold", color=WHITE if y else BG)
    fig.text(0.06, 0.06, f"{scalar / custom:.3f}× speedup  ·  16,340 audio samples  ·  TTA simulation, -O2", fontsize=18, color=MUTED)
    save(fig, "fir-cycle-comparison.svg", "FIR filter payload cycles", "Scalar: 5,394,931 cycles. FIRMAC: 4,251,136 cycles. Zero-baseline comparison from submitted results.")

    parts = power["power_mW"]
    fig = plt.figure(figsize=(14, 8.8), dpi=100, facecolor=BG)
    fig.text(0.065, 0.89, "FPGA / POWERPLAY ESTIMATE", color=RED, fontsize=18, weight="bold")
    fig.text(0.065, 0.79, f"{parts['total']:.2f} mW", fontsize=43, weight="bold")
    fig.text(0.065, 0.72, "Total thermal power · Cyclone III · 25 MHz", fontsize=20, color=MUTED)
    ax = fig.add_axes([0.225, 0.225, 0.68, 0.37])
    vals = [parts["core_static"], parts["core_dynamic"], parts["io"]]
    ax.barh([2, 1, 0], vals, height=0.49, color=[RED, GREY, "#c2c0c8"], zorder=3)
    ax.set_yticks([2, 1, 0], ["Core static", "Core dynamic", "I/O"])
    ax.set_xlim(0, 120)
    ax.set_ylim(-0.65, 2.65)
    ax.xaxis.set_major_locator(MultipleLocator(20))
    ax.set_xlabel("Estimated power (mW)", fontsize=17, labelpad=18)
    axes_style(ax)
    for y, val in zip([2, 1, 0], vals):
        ax.text(val + 2, y, f"{val:.2f}", va="center", fontsize=21, weight="bold")
    fig.text(0.065, 0.085, "1.20 V core · 85°C junction · 1.8 ms post-fit activity window", fontsize=17, color=MUTED)
    fig.text(0.065, 0.042, "Simulation based estimate; no physical board measurement.", fontsize=16, color=MUTED)
    save(fig, "fir-power-breakdown.svg", "FIR system power estimate", "PowerPlay estimate: core static 96.68 mW, core dynamic 26.10 mW, I/O 32.40 mW. Reported total 155.19 mW. Components are rounded separately.")


if __name__ == "__main__":
    main()
