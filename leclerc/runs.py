"""Shared settings and helpers for the simulation scripts."""

import os
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd

from leclerc.epidemic import simulate
from leclerc.sources import DEATHS_PER_INFECTION, FRUCTIDOR_TO_MINISTER, MONTHLY_DEATHS

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
DATA = ROOT / "data"

BLOCKS = 24
RUNS_PER_BLOCK = 10_000

# Men alive on 1 April: largest reading of the letter of 7 May, and Leclerc's own count.
STARTS = {"high": (14_500, 18_500), "low": (11_000, 13_000)}
# Number of outbreaks and longest extra delay in days.
OUTBREAKS = {"one epidemic": (1, 0), "four ports": (4, 90)}
MODERN = 0.161  # upper end of the modern range, deaths per infection
MODERN_RANGE = (0.016, 0.161)
MODERN_EXACT = DEATHS_PER_INFECTION[2]


def monthly_targets(fructidor=None, messidor=True):
    """Leclerc's monthly figures from Floreal to Fructidor, without Thermidor."""
    months = ["Floreal", "Prairial", "Messidor", "Fructidor"]
    targets = {m: MONTHLY_DEATHS[m] for m in months}
    if fructidor is not None:
        targets["Fructidor"] = fructidor
    if not messidor:
        del targets["Messidor"]
    return targets


FRUCTIDOR_VALUES = (MONTHLY_DEATHS["Fructidor"], FRUCTIDOR_TO_MINISTER)


def _block(task):
    seed, options = task
    return simulate(RUNS_PER_BLOCK, seed, **options)


def run_blocks(first_seed, blocks=BLOCKS, **options):
    """Run independent blocks of simulations in parallel, one seed per block."""
    tasks = [(first_seed + k, options) for k in range(blocks)]
    workers = min(blocks, max(1, (os.cpu_count() or 2) - 1), 8)
    with Pool(workers) as pool:
        return pd.concat(pool.map(_block, tasks), ignore_index=True)


def interval(values, name, digits=3):
    """Median and central 95 percent of a set of values, as three named columns."""
    if len(values) == 0:
        low = median = high = np.nan
    else:
        low, median, high = np.percentile(values, [2.5, 50, 97.5])
    return {
        f"{name}_median": round(median, digits),
        f"{name}_low": round(low, digits),
        f"{name}_high": round(high, digits),
    }


def write(rows, name):
    """Save a list of rows to results/<name>.csv and print the table."""
    RESULTS.mkdir(exist_ok=True)
    table = pd.DataFrame(rows)
    table.to_csv(RESULTS / f"{name}.csv", index=False)
    print(f"\n{name}\n{table.to_string(index=False)}", flush=True)
    return table
