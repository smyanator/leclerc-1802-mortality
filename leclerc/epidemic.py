"""Stochastic-parameter epidemic model of yellow fever in the French army, 1802.

Each run draws one value for every unknown parameter, then follows the army day
by day from 1 April to 2 November 1802. Infection spreads through soldiers and
through residents who are not immune. Soldiers die of yellow fever at the drawn
fatality per infection, after a fixed delay, and are lost to all other causes at
a constant daily rate.
"""

import datetime as dt
from math import lgamma

import numpy as np
import pandas as pd

START = dt.date(1802, 4, 1)
DAYS = 216
MAX_INTERVAL = 52  # longest interval between infections, in days


def day(month, day_of_month):
    """Days from 1 April 1802 to a date in 1802."""
    return (dt.date(1802, month, day_of_month) - START).days


WINDOWS = {
    "Floreal": (day(4, 21), day(5, 20)),
    "Prairial": (day(5, 21), day(6, 19)),
    "Messidor": (day(6, 20), day(7, 19)),
    "Thermidor": (day(7, 20), day(8, 18)),
    "Fructidor": (day(8, 19), day(9, 17)),
}

# Reinforcements reported by Leclerc: men, first and last possible day of arrival.
# The 910 men who came after 13 September are left out, because the balance sheet
# of 16 September does not count them.
DATED_ARRIVALS = (
    (2000, day(6, 11), day(7, 6)),
    (1000, day(7, 7), day(8, 6)),
    (850, day(8, 7), day(8, 25)),
    (2882, day(8, 26), day(9, 13)),
)


def simulate(
    runs,
    seed,
    start=None,
    ports=1,
    spread=0,
    reinforced=True,
    fatality=(0.01, 0.95),
    other_losses=0.10,
    reproduction=(2, 7.1),
    interval=(14, 24),
    interval_cv=0.35,
):
    """Simulate `runs` epidemics and return one row of parameters and outcomes per run.

    start         Range of men alive on 1 April, with the reinforcements dated by
                  Leclerc. None uses strengths derived from Lacroix's totals.
    ports         Number of separate outbreaks.
    spread        Longest extra delay, in days, before outbreaks after the first.
    reinforced    Whether later arrivals join the army (Lacroix strengths only).
    fatality      Range of deaths per infection.
    other_losses  Upper limit on losses from other causes, as a share per 30 days.
    reproduction  Range of the basic reproduction number.
    interval      Range of the mean interval between infections, in days.
    interval_cv   Coefficient of variation of that interval.
    """
    rng = np.random.default_rng(seed)

    def draw(low, high):
        return rng.uniform(low, high, runs).astype(np.float32)

    # The order of the draws is fixed so that a seed always gives the same runs.
    r0 = draw(*reproduction)
    mean_interval = draw(*interval)
    ifr = draw(*fatality)
    other = draw(0, other_losses) / 30
    residents_per_soldier = draw(0.25, 3)
    residents_immune = draw(0.6, 0.95)
    first_infections = 10 ** draw(1, 2.5)
    delay = draw(8, 14)

    row = np.arange(runs)
    arrivals = np.zeros((runs, DAYS), np.float32)
    if start is not None:
        strength = rng.uniform(*start, runs).astype(np.float32)
        for men, first, last in DATED_ARRIVALS:
            arrivals[row, rng.integers(first, last + 1, runs)] += men
    else:
        landed = rng.uniform(19500, 25000, runs)
        lost_in_spring = rng.uniform(2000, 5000, runs)
        strength = (landed - lost_in_spring - 600).astype(np.float32)
        if reinforced:
            for _ in range(4):
                arrivals[row, rng.integers(day(5, 21), day(8, 1), runs)] += 750
            sent = rng.uniform(34000, 35131, runs)
            late = np.clip(sent - (strength + 600) - 3000 - 2000, 0, None) / 6
            for _ in range(6):
                arrivals[row, rng.integers(day(8, 6), day(10, 25), runs)] += late

    weights = _interval_weights(mean_interval, interval_cv)
    share = rng.dirichlet([3] * ports, runs).astype(np.float32)
    delay_days = np.round(delay).astype(int)
    losses = np.zeros((runs, DAYS), np.float32)
    infected = 0

    for port in range(ports):
        onset = rng.integers(0, 20, runs)
        if port > 0:
            onset = onset + rng.integers(0, spread + 1, runs)
        size = share[:, port]
        susceptible = strength * size
        alive = susceptible.copy()
        residents = residents_per_soldier * susceptible
        susceptible_residents = residents * (1 - residents_immune)
        infections = np.zeros((runs, DAYS + MAX_INTERVAL), np.float32)
        fever_deaths = np.zeros((runs, DAYS + 30), np.float32)

        for t in range(DAYS):
            joining = arrivals[:, t] * size
            susceptible = susceptible + joining
            alive = alive + joining

            recent = np.einsum("ij,ij->i", infections[:, t:t + MAX_INTERVAL], weights)
            force = r0 * recent / np.maximum(alive + residents, 1)
            risk = 1 - np.exp(-force)
            new_soldiers = susceptible * risk
            new_residents = susceptible_residents * risk
            introduced = np.where(onset == t, first_infections * np.maximum(size, 0.1), 0)
            new_soldiers = np.minimum(new_soldiers + introduced, susceptible)

            susceptible = susceptible - new_soldiers
            susceptible_residents = susceptible_residents - new_residents
            infections[:, t + MAX_INTERVAL] = new_soldiers + new_residents
            infected = infected + new_soldiers

            fever_deaths[row, t + delay_days] += new_soldiers * ifr
            other_today = alive * other
            susceptible = susceptible * (1 - other)
            losses[:, t] += other_today + fever_deaths[:, t]
            alive = np.maximum(alive - other_today - fever_deaths[:, t], 0)

    to_october = slice(0, day(10, 7) + 1)
    table = {
        "ifr": ifr,
        "other": other * 3000,  # per 100 men per 30 days
        "attack": infected / (strength + arrivals.sum(1)),
        "alive": strength + arrivals[:, to_october].sum(1) - losses[:, to_october].sum(1),
    }
    for month, (first, last) in WINDOWS.items():
        table[month] = losses[:, first:last + 1].sum(1)
    return pd.DataFrame(table)


def _interval_weights(mean_interval, cv):
    """Discrete gamma weights for the interval between infections, most recent day last."""
    lag = np.arange(1, MAX_INTERVAL + 1)
    shape = 1 / cv**2
    scale = mean_interval[:, None] / shape
    weights = np.exp(
        (shape - 1) * np.log(lag)[None]
        - lag[None] / scale
        - shape * np.log(scale)
        - lgamma(shape)
    )
    weights = weights / weights.sum(1, keepdims=True)
    return weights.astype(np.float32)[:, ::-1]


def matches_months(table, targets, tolerance=0.30):
    """True for runs in which every listed month is within the tolerance of its target."""
    return worst_month_error(table, targets) <= tolerance


def worst_month_error(table, targets):
    """Largest relative error across the listed months, for each run."""
    goal = np.array(list(targets.values()), float)
    return np.abs(table[list(targets)].values / goal - 1).max(1)


def matches_balance_sheet(table, alive, tolerance=0.20):
    """True for runs whose number of men alive on 7 October is within the tolerance."""
    return ((table["alive"] / alive - 1).abs() <= tolerance).values
