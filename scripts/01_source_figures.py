"""Check the printed figures and estimate monthly death rates (Table 4)."""

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from leclerc import sources as src
from leclerc.runs import RESULTS, interval, write

DRAWS = 200_000


def monthly_rates():
    """Deaths per 100 men per 30 days, over 200,000 draws of the unknown army strength."""
    rng = np.random.default_rng(1802)
    landed = rng.uniform(19500, 25000, DRAWS)
    combat = rng.uniform(2000, 5000, DRAWS)
    sent = rng.uniform(34000, 35131, DRAWS)
    late = np.clip(sent - landed - 3000, 0, None)
    cuts = np.sort(rng.uniform(0, 1, (DRAWS, 2)), axis=1)
    late_share = rng.dirichlet([1, 1, 1], DRAWS)
    arrivals = {
        "Floreal": 0,
        "Prairial": 3000 * cuts[:, 0],
        "Messidor": 3000 * (cuts[:, 1] - cuts[:, 0]),
        "Thermidor": 3000 * (1 - cuts[:, 1]) + late * late_share[:, 0],
        "Fructidor": late * late_share[:, 1],
    }
    # No total survives for Thermidor. The range runs from Prairial's total to
    # Messidor's projection scaled by the change in deaths at the Mole.
    messidor = src.MONTHLY_DEATHS["Messidor"]
    scaled = round(messidor * src.MOLE_THERMIDOR / src.MOLE_MESSIDOR)
    thermidor = rng.uniform(src.MONTHLY_DEATHS["Prairial"], scaled, DRAWS)

    strength = landed - combat - src.MONTHLY_DEATHS["Germinal"]
    rows = []
    for month, joining in arrivals.items():
        deaths = thermidor if month == "Thermidor" else src.MONTHLY_DEATHS[month]
        end = strength + joining - deaths
        mean = (strength + end) / 2
        rows.append({
            "month": month,
            "deaths": round(float(np.median(deaths)), 1),
            **interval(strength, "strength", 0),
            **interval(100 * deaths / mean, "rate", 1),
        })
        if month == "Fructidor":  # second figure, given to the Minister
            low = src.FRUCTIDOR_TO_MINISTER
            mean = strength + (joining - low) / 2
            rows.append({
                "month": "Fructidor, to the Minister",
                "deaths": low,
                **interval(strength, "strength", 0),
                **interval(100 * low / mean, "rate", 1),
            })
        strength = end
    return rows


def source_checks():
    """Sums and comparisons quoted in the paper."""
    losses = src.LACROIX_LOSSES
    sent, survivors = src.LACROIX_SENT, src.LACROIX_SURVIVORS
    residual = sent - survivors - losses["Soldiers killed in war"]
    sick = losses["Soldiers dead of sickness"]
    itemized = (src.MOLE_MESSIDOR + src.MOLE_THERMIDOR + src.FOUR_TOWNS_TWO_MONTHS
                + src.FORT_LIBERTE)
    five_places = src.MOLE_MESSIDOR + src.FOUR_TOWNS_TWO_MONTHS / 2
    regiments = pd.Series([v for rates in src.BRITISH_REGIMENTS.values() for v in rates])
    checks = [
        ("Itemized hospital deaths", itemized),
        ("Share of the Messidor projection in the five places with returns",
         round(five_places / src.MONTHLY_DEATHS["Messidor"], 2)),
        ("Sum of the lines in Lacroix's table", sum(losses.values())),
        ("Lacroix: men sent, less survivors and combat deaths", residual),
        ("Lacroix: printed sickness deaths less that remainder", sick - residual),
        ("Lacroix: sickness deaths per 100 men sent", round(100 * sick / sent, 1)),
        ("British regiment-months recorded", len(regiments)),
        ("British regiment-months at 31.1 per 100 or more", int((regiments >= 31.1).sum())),
    ]
    for label, value in zip(("low", "central", "high"), src.DEATHS_PER_INFECTION):
        checks.append((f"Modern deaths per infection, {label}", round(value, 4)))
        checks.append((f"Deaths among {sent:,} men if all were infected, {label}", round(sent * value)))
    return [{"check": c, "value": v} for c, v in checks]


if __name__ == "__main__":
    write(monthly_rates(), "monthly_rates")
    write(source_checks(), "source_checks")
    print(f"\nTables written to {RESULTS.name}/")
