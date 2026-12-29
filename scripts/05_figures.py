"""Draw Figures 1 to 4 (PNG at 600 dpi and PDF)."""

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import Patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from leclerc.runs import DATA, RESULTS, ROOT
from leclerc.sources import BRITISH_FORCE_1795, DEATHS_PER_INFECTION, MONTHLY_DEATHS

FIGURES = ROOT / "figures"
FRENCH, BRITISH, FEVER, RETURNS = "#1F4E79", "#8A8A8A", "#E3B23C", "#B8372B"

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Arial", "Helvetica", "Liberation Sans", "DejaVu Sans"],
    "font.size": 9, "axes.labelsize": 9, "xtick.labelsize": 9, "ytick.labelsize": 9,
    "legend.fontsize": 9, "legend.frameon": False, "legend.handlelength": 1.6,
    "axes.linewidth": 0.6, "xtick.direction": "in", "ytick.direction": "in",
    "xtick.major.width": 0.6, "ytick.major.width": 0.6,
    "figure.constrained_layout.use": True, "pdf.fonttype": 42,
})


def new_figure(height_mm, width_mm=140):
    return plt.subplots(figsize=(width_mm / 25.4, height_mm / 25.4))


def open_frame(ax):
    ax.spines[["top", "right"]].set_visible(False)


def save(fig, name):
    FIGURES.mkdir(exist_ok=True)
    fig.savefig(FIGURES / f"{name}.png", dpi=600, facecolor="white")
    fig.savefig(FIGURES / f"{name}.pdf")
    plt.close(fig)


def thousands(ax, top, step):
    ticks = range(0, top + 1, step)
    ax.set_yticks(ticks, [f"{t:,}" for t in ticks])


def hospital_map():
    """Figure 1: hospitals with itemized returns of deaths."""
    coast = pd.read_csv(DATA / "hispaniola_coast.csv")
    places = pd.read_csv(DATA / "places.csv")
    fig, ax = new_figure(103)
    ax.set_facecolor("#EDF3F8")
    for (country, _), ring in coast.groupby(["country", "ring"], sort=False):
        fill = "#F4EFE4" if country == "Haiti" else "#FBFAF7"
        ax.fill(ring.lon, ring.lat, fc=fill, ec="#7A7A7A", lw=0.6)
    styles = {
        True: dict(marker="o", mfc=RETURNS, label="Itemized return of hospital deaths"),
        False: dict(marker="s", mfc="white", label="No itemized return printed"),
    }
    labelled = set()
    for place in places[places.kind != "town"].itertuples():
        has_return = place.kind == "return"
        style = dict(styles[has_return])
        if has_return in labelled:
            style.pop("label")
        labelled.add(has_return)
        ax.plot(place.lon, place.lat, ls="", mec="black", ms=5.5, mew=0.8, zorder=4, **style)
        ax.annotate(place.name, (place.lon, place.lat), xytext=(place.dx, place.dy),
                    textcoords="offset points", ha=place.ha,
                    va="bottom" if place.dy >= 3 else "center")
    ax.set_xlim(-74.75, -71.2)
    ax.set_ylim(17.9, 20.35)
    ax.set_aspect(1 / np.cos(np.radians(19)))
    ax.set_xticks([-74, -73, -72], ["74°W", "73°W", "72°W"])
    ax.set_yticks([18, 19, 20], ["18°N", "19°N", "20°N"])
    scale = 50 / (111.32 * np.cos(np.radians(19)))
    ax.plot([-74.5, -74.5 + scale], [19, 19], color="black", lw=1.8)
    ax.text(-74.5 + scale / 2, 19.03, "50 km", ha="center", va="bottom")
    handles, labels = ax.get_legend_handles_labels()
    order = np.argsort(labels)
    ax.legend([handles[i] for i in order], [labels[i] for i in order], loc="upper right")
    save(fig, "figure1")


def monthly_losses():
    """Figure 2: monthly losses reported by Leclerc."""
    months = [
        ("Germinal", "Germinal\nMar 22 to\nApr 20"), ("Floreal", "Floréal\nApr 21 to\nMay 20"),
        ("Prairial", "Prairial\nMay 21 to\nJun 19"), ("Messidor", "Messidor\nJun 20 to\nJul 19"),
        ("Thermidor", "Thermidor\nJul 20 to\nAug 18"), ("Fructidor", "Fructidor\nAug 19 to\nSep 17"),
    ]
    fig, ax = new_figure(80)
    for i, (month, _) in enumerate(months):
        value = MONTHLY_DEATHS.get(month)
        if value is None:
            ax.text(i, 120, "No total\nfound", ha="center", va="bottom", color="#555555")
            continue
        projected = month == "Messidor"
        ax.bar(i, value, 0.7, color="white" if projected else FRENCH, edgecolor=FRENCH,
               hatch="////" if projected else None, lw=0.9)
        prefix = ">" if month == "Fructidor" else ""
        ax.text(i, value + 80, f"{prefix}{value:,}", ha="center", va="bottom")
    ax.set_xticks(range(6), [label for _, label in months])
    ax.tick_params(axis="x", length=0)
    ax.set_ylim(0, 6400)
    thousands(ax, 5000, 1000)
    ax.set_ylabel("Reported losses (men per month)")
    ax.set_xlabel("Month, Year X (1802)")
    open_frame(ax)
    ax.legend(
        [Patch(fc=FRENCH, ec=FRENCH), Patch(fc="white", ec=FRENCH, hatch="////")],
        ["Reported monthly total", "Projected from reported daily rate (160 per day)"],
        loc="upper left",
    )
    save(fig, "figure2")


def death_rates():
    """Figure 3: monthly death rates, French army 1802 and British army 1795."""
    rates = pd.read_csv(RESULTS / "monthly_rates.csv").set_index("month")
    middle = {"Floreal": 5.13, "Prairial": 6.13, "Messidor": 7.13, "Fructidor": 9.08}
    shown = rates.loc[list(middle)]
    fig, ax = new_figure(80)
    ax.plot([m + 0.5 for m in BRITISH_FORCE_1795], list(BRITISH_FORCE_1795.values()), "s-",
            color=BRITISH, ms=5.5, lw=1.4, label="British army, 1795")
    ax.errorbar(list(middle.values()), shown.rate_median,
                yerr=[shown.rate_median - shown.rate_low, shown.rate_high - shown.rate_median],
                fmt="o", color=FRENCH, ms=6, elinewidth=1.4,
                label="French army, 1802 (median and 95% range)")
    ax.set_xlim(4.6, 12.1)
    ax.set_xticks([m + 0.5 for m in range(5, 12)], ["May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov"])
    ax.set_ylim(0, 108)
    ax.set_yticks(range(0, 81, 20))
    ax.set_ylabel("Deaths per 100 men per month")
    ax.set_xlabel("Month")
    ax.legend(loc="upper left")
    open_frame(ax)
    save(fig, "figure3")


def reported_and_attributable():
    """Figure 4: reported losses and the most that yellow fever could explain."""
    losses = pd.read_csv(DATA / "reported_losses.csv")
    ceiling = (losses.men * DEATHS_PER_INFECTION[2]).round(-2)
    fig, ax = new_figure(84)
    x = np.arange(len(losses))
    series = (
        (-0.19, losses.reported_loss, FRENCH, "Reported loss"),
        (0.19, ceiling, FEVER, "Maximum attributable to yellow fever at modern fatality"),
    )
    for offset, values, colour, label in series:
        ax.bar(x + offset, values, 0.36, color=colour, edgecolor="black", lw=0.6, label=label)
        for i, value in enumerate(values):
            ax.text(i + offset, value + 300, f"{value:,.0f}", ha="center", va="bottom")
    ax.set_xticks(x, ["Leclerc, landing\nto October 1802", "Lacroix, soldiers\ndead of sickness",
                      "Leclerc, April 1\nto October 1802"])
    ax.tick_params(axis="x", length=0)
    ax.set_ylim(0, 27500)
    thousands(ax, 20000, 5000)
    ax.set_ylabel("Number of men")
    ax.legend(loc="upper left")
    open_frame(ax)
    save(fig, "figure4")


if __name__ == "__main__":
    hospital_map()
    monthly_losses()
    death_rates()
    reported_and_attributable()
    print("Figures written to figures/")
